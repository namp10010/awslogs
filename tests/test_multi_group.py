import unittest
from unittest.mock import MagicMock, patch
import sys
import json
import time
import threading
from io import StringIO

# Mock dependencies
sys.modules['pytz'] = MagicMock()
sys.modules['boto3'] = MagicMock()
sys.modules['botocore'] = MagicMock()
sys.modules['botocore.compat'] = MagicMock()
sys.modules['botocore.compat'].json = json
sys.modules['jmespath'] = MagicMock()
sys.modules['termcolor'] = MagicMock()
def mock_colored(text, *args, **kwargs):
    return text
sys.modules['termcolor'].colored = mock_colored
sys.modules['dateutil'] = MagicMock()
sys.modules['dateutil.parser'] = MagicMock()
sys.modules['dateutil.tz'] = MagicMock()

from awslogs.core import AWSLogs

class TestMultiGroup(unittest.TestCase):

    def setUp(self):
        self.mock_client = MagicMock()
        self.patcher = patch('awslogs.core.boto3_client', return_value=self.mock_client)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_multi_group_fetching(self):
        # Setup AWSLogs with multiple groups
        logs = AWSLogs(
            log_group_name='group1',
            log_groups=['group1', 'group2'],
            aws_region='us-east-1',
            log_stream_name='ALL'
        )
        
        # Mock filter_log_events to return different events based on logGroupName
        def side_effect(**kwargs):
            group = kwargs.get('logGroupName')
            if group == 'group1':
                return {
                    "events": [{
                        "eventId": "1",
                        "timestamp": 1600000000000,
                        "ingestionTime": 1600000000000,
                        "message": "message from group1",
                        "logStreamName": "stream1"
                    }]
                }
            elif group == 'group2':
                return {
                    "events": [{
                        "eventId": "2",
                        "timestamp": 1600000000000,
                        "ingestionTime": 1600000000000,
                        "message": "message from group2",
                        "logStreamName": "stream2"
                    }]
                }
            return {}

        self.mock_client.filter_log_events.side_effect = side_effect
        
        # Capture stdout
        captured_output = StringIO()
        sys.stdout = captured_output
        
        try:
            logs.list_logs()
        except Exception:
            import traceback
            traceback.print_exc()
        finally:
            sys.stdout = sys.__stdout__

        output = captured_output.getvalue()
        
        # Verify output contains messages from both groups
        self.assertIn("message from group1", output)
        self.assertIn("message from group2", output)
        # Verify group names are present (if colored output includes them)
        self.assertIn("group1", output)
        self.assertIn("group2", output)

if __name__ == '__main__':
    unittest.main()
