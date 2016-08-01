import unittest
from unittest.mock import MagicMock, patch
import sys
from unittest.mock import MagicMock

# Mock all external dependencies
sys.modules['pytz'] = MagicMock()
sys.modules['boto3'] = MagicMock()
sys.modules['botocore'] = MagicMock()
sys.modules['botocore.compat'] = MagicMock()
import json
sys.modules['botocore.compat'].json = json
sys.modules['jmespath'] = MagicMock()
sys.modules['termcolor'] = MagicMock()
sys.modules['dateutil'] = MagicMock()
sys.modules['dateutil.parser'] = MagicMock()
sys.modules['dateutil.tz'] = MagicMock()

# Make colored return the text
def mock_colored(text, *args, **kwargs):
    return text
sys.modules['termcolor'].colored = mock_colored

from awslogs.core import AWSLogs
import json
import sys
from io import StringIO
import traceback

class TestFilterTs(unittest.TestCase):

    def setUp(self):
        self.mock_client = MagicMock()
        self.patcher = patch('awslogs.core.boto3_client', return_value=self.mock_client)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()

    def test_filter_ts_from_json(self):
        # Setup
        logs = AWSLogs(
            log_group_name='test_group',
            aws_region='us-east-1',
            log_stream_name='ALL'
        )
        
        # Mock generator to yield one event
        event_message = json.dumps({"ts": 1234567890, "message": "hello", "other": "value"})
        event = {
            "eventId": "1",
            "timestamp": 1600000000000,
            "ingestionTime": 1600000000000,
            "message": event_message,
            "logStreamName": "stream1"
        }
        
        # We need to mock the generator or the client response. 
        # Mocking client.filter_log_events is easier.
        self.mock_client.filter_log_events.return_value = {
            "events": [event]
        }
        
        # Capture stdout
        captured_output = StringIO()
        sys.stdout = captured_output
        
        try:
            # We need to force the consumer to stop after one event.
            # The consumer loop runs until generator yields do_wait or returns.
            # The generator yields do_wait if no nextToken.
            # The consumer returns if event is do_wait and watch is False.
            # So this should work fine with default watch=False.
            logs.list_logs()
        except Exception as e:
            pass
        finally:
            sys.stdout = sys.__stdout__

        output = captured_output.getvalue()
    def test_filter_ts_from_json_localtime_enabled(self):
        # Setup
        logs = AWSLogs(
            log_group_name='test_group',
            aws_region='us-east-1',
            log_stream_name='ALL',
            output_localtime_enabled=True
        )
        
        # Mock generator to yield one event
        event_message = json.dumps({"ts": 1234567890, "message": "hello", "other": "value"})
        event = {
            "eventId": "1",
            "timestamp": 1600000000000,
            "ingestionTime": 1600000000000,
            "message": event_message,
            "logStreamName": "stream1"
        }
        
        self.mock_client.filter_log_events.return_value = {
            "events": [event]
        }
        
        # Capture stdout
        captured_output = StringIO()
        sys.stdout = captured_output
        
        try:
            logs.list_logs()
        except Exception:
            traceback.print_exc()
        finally:
            sys.stdout = sys.__stdout__

        output = captured_output.getvalue()
        
        # Check if ts is removed
        self.assertNotIn('"ts": 1234567890', output)
        self.assertIn('"message": "hello"', output)
        self.assertIn('"other": "value"', output)

    def test_filter_ts_from_json_localtime_disabled(self):
        # Setup
        logs = AWSLogs(
            log_group_name='test_group',
            aws_region='us-east-1',
            log_stream_name='ALL',
            output_localtime_enabled=False
        )
        
        # Mock generator to yield one event
        event_message = json.dumps({"ts": 1234567890, "message": "hello", "other": "value"})
        event = {
            "eventId": "1",
            "timestamp": 1600000000000,
            "ingestionTime": 1600000000000,
            "message": event_message,
            "logStreamName": "stream1"
        }
        
        self.mock_client.filter_log_events.return_value = {
            "events": [event]
        }
        
        # Capture stdout
        captured_output = StringIO()
        sys.stdout = captured_output
        
        try:
            logs.list_logs()
        except Exception:
            traceback.print_exc()
        finally:
            sys.stdout = sys.__stdout__

        output = captured_output.getvalue()
        
        # Check if ts is KEPT
        self.assertIn('"ts": 1234567890', output)
        self.assertIn('"message": "hello"', output)
        self.assertIn('"other": "value"', output)

    def test_no_ts_field(self):
        logs = AWSLogs(log_group_name='test_group', log_stream_name='ALL')
        event_message = json.dumps({"message": "hello", "other": "value"})
        event = {
            "eventId": "2",
            "timestamp": 1600000000000,
            "ingestionTime": 1600000000000,
            "message": event_message,
            "logStreamName": "stream1"
        }
        self.mock_client.filter_log_events.return_value = {"events": [event]}
        
        captured_output = StringIO()
        sys.stdout = captured_output
        try:
            logs.list_logs()
        except Exception:
            traceback.print_exc()
        finally:
            sys.stdout = sys.__stdout__
            
        output = captured_output.getvalue()
        self.assertIn('"message": "hello"', output)

    def test_not_json(self):
        logs = AWSLogs(log_group_name='test_group', log_stream_name='ALL')
        event_message = "Not a json message"
        event = {
            "eventId": "3",
            "timestamp": 1600000000000,
            "ingestionTime": 1600000000000,
            "message": event_message,
            "logStreamName": "stream1"
        }
        self.mock_client.filter_log_events.return_value = {"events": [event]}
        
        captured_output = StringIO()
        sys.stdout = captured_output
        try:
            logs.list_logs()
        except Exception:
            traceback.print_exc()
        finally:
            sys.stdout = sys.__stdout__
            
        output = captured_output.getvalue()
        self.assertIn("Not a json message", output)

if __name__ == '__main__':
    unittest.main()
