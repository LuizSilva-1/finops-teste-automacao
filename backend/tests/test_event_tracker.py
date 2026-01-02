import pytest
from datetime import datetime, timedelta
from backend.services.event_tracker import EventTrackerService
from backend.models.event import AWSEvent, EventType, ResourceType


@pytest.fixture
def event_tracker():
    """Fixture para EventTrackerService"""
    return EventTrackerService()


@pytest.fixture
def sample_cloudtrail_event():
    """Evento CloudTrail de exemplo"""
    return {
        'eventID': 'test-event-123',
        'eventTime': '2026-01-02T10:30:00Z',
        'eventName': 'RunInstances',
        'eventSource': 'ec2.amazonaws.com',
        'awsRegion': 'us-east-1',
        'sourceIPAddress': '192.168.1.1',
        'userIdentity': {
            'type': 'IAMUser',
            'userName': 'john.doe',
            'principalId': 'AIDAI23HXK2LO4X5ABCDE'
        },
        'requestParameters': {
            'instancesSet': {
                'items': [
                    {
                        'instanceType': 't3.micro',
                        'imageId': 'ami-12345678'
                    }
                ]
            },
            'tagSet': {
                'items': [
                    {'key': 'Environment', 'value': 'production'},
                    {'key': 'CostCenter', 'value': 'engineering'}
                ]
            }
        },
        'responseElements': {
            'instancesSet': {
                'items': [
                    {
                        'instanceId': 'i-1234567890abcdef0',
                        'instanceType': 't3.micro'
                    }
                ]
            }
        },
        'resources': [
            {
                'type': 'AWS::EC2::Instance',
                'ARN': 'arn:aws:ec2:us-east-1:123456789012:instance/i-1234567890abcdef0'
            }
        ]
    }


def test_determine_event_type_create(event_tracker):
    """Testa determinação de tipo CREATE"""
    assert event_tracker._determine_event_type('RunInstances') == EventType.CREATE
    assert event_tracker._determine_event_type('CreateBucket') == EventType.CREATE
    assert event_tracker._determine_event_type('LaunchDBInstance') == EventType.CREATE


def test_determine_event_type_delete(event_tracker):
    """Testa determinação de tipo DELETE"""
    assert event_tracker._determine_event_type('TerminateInstances') == EventType.DELETE
    assert event_tracker._determine_event_type('DeleteBucket') == EventType.DELETE
    assert event_tracker._determine_event_type('RemoveFunction') == EventType.DELETE


def test_determine_event_type_modify(event_tracker):
    """Testa determinação de tipo MODIFY"""
    assert event_tracker._determine_event_type('ModifyInstanceAttribute') == EventType.MODIFY
    assert event_tracker._determine_event_type('UpdateTable') == EventType.MODIFY


def test_extract_user_name(event_tracker):
    """Testa extração de nome de usuário"""
    # IAM User
    user_identity = {
        'type': 'IAMUser',
        'userName': 'john.doe'
    }
    assert event_tracker._extract_user_name(user_identity) == 'john.doe'
    
    # Assumed Role
    user_identity = {
        'type': 'AssumedRole',
        'principalId': 'AROAI23HXK2LO4X5ABCDE:session-name'
    }
    assert event_tracker._extract_user_name(user_identity) == 'session-name'


def test_process_cloudtrail_event(event_tracker, sample_cloudtrail_event):
    """Testa processamento de evento CloudTrail"""
    aws_event = event_tracker.process_cloudtrail_event(sample_cloudtrail_event)
    
    assert isinstance(aws_event, AWSEvent)
    assert aws_event.event_id == 'test-event-123'
    assert aws_event.event_type == EventType.CREATE
    assert aws_event.event_name == 'RunInstances'
    assert aws_event.resource_type == ResourceType.EC2_INSTANCE
    assert aws_event.resource_id == 'i-1234567890abcdef0'
    assert aws_event.user_name == 'john.doe'
    assert aws_event.region == 'us-east-1'
    assert aws_event.tags['Environment'] == 'production'


def test_extract_resource_info_ec2(event_tracker, sample_cloudtrail_event):
    """Testa extração de informações de recurso EC2"""
    resource_info = event_tracker._extract_resource_info(sample_cloudtrail_event)
    
    assert resource_info['type'] == ResourceType.EC2_INSTANCE
    assert resource_info['id'] == 'i-1234567890abcdef0'
    assert len(resource_info['tags']) == 2


def test_extract_resource_info_rds(event_tracker):
    """Testa extração de informações de recurso RDS"""
    event = {
        'eventSource': 'rds.amazonaws.com',
        'requestParameters': {
            'dBInstanceIdentifier': 'my-database'
        },
        'resources': []
    }
    
    resource_info = event_tracker._extract_resource_info(event)
    
    assert resource_info['type'] == ResourceType.RDS_INSTANCE
    assert resource_info['id'] == 'my-database'
    assert resource_info['name'] == 'my-database'


def test_extract_resource_info_s3(event_tracker):
    """Testa extração de informações de bucket S3"""
    event = {
        'eventSource': 's3.amazonaws.com',
        'requestParameters': {
            'bucketName': 'my-bucket'
        },
        'resources': []
    }
    
    resource_info = event_tracker._extract_resource_info(event)
    
    assert resource_info['type'] == ResourceType.S3_BUCKET
    assert resource_info['id'] == 'my-bucket'


def test_map_resource_type(event_tracker):
    """Testa mapeamento de tipos de recurso"""
    assert event_tracker._map_resource_type('AWS::EC2::Instance') == ResourceType.EC2_INSTANCE
    assert event_tracker._map_resource_type('AWS::RDS::DBInstance') == ResourceType.RDS_INSTANCE
    assert event_tracker._map_resource_type('AWS::S3::Bucket') == ResourceType.S3_BUCKET
    assert event_tracker._map_resource_type('Unknown') == ResourceType.OTHER
