#!/usr/bin/env python3
"""Test MCAP Message API to find the correct constructor signature."""

import tempfile
import os

def test_message_api():
    try:
        from mcap.writer import Writer
        from mcap.records import Schema, Channel, Message
        
        # Create a temporary file
        with tempfile.NamedTemporaryFile(suffix='.mcap', delete=False) as f:
            temp_path = f.name
        
        try:
            # Test different API approaches
            with open(temp_path, 'wb') as fh:
                writer = Writer(fh)
                
                # First register a schema and channel
                sch_id = writer.register_schema("test", "json", b"")
                ch_id = writer.register_channel("/test", "json", sch_id)
                
                # Approach 1: With sequence parameter
                try:
                    msg1 = Message(
                        channel_id=ch_id,
                        log_time=1000,
                        publish_time=1000,
                        data=b"test",
                        sequence=0
                    )
                    print("✓ Approach 1 works: Message(channel_id, log_time, publish_time, data, sequence)")
                    return "approach1"
                except Exception as e:
                    print(f"✗ Approach 1 failed: {e}")
                
                # Approach 2: Without sequence parameter
                try:
                    msg2 = Message(
                        channel_id=ch_id,
                        log_time=1000,
                        publish_time=1000,
                        data=b"test"
                    )
                    print("✓ Approach 2 works: Message(channel_id, log_time, publish_time, data)")
                    return "approach2"
                except Exception as e:
                    print(f"✗ Approach 2 failed: {e}")
                
                # Approach 3: Different parameter order
                try:
                    msg3 = Message(
                        sequence=0,
                        channel_id=ch_id,
                        log_time=1000,
                        publish_time=1000,
                        data=b"test"
                    )
                    print("✓ Approach 3 works: Message(sequence, channel_id, log_time, publish_time, data)")
                    return "approach3"
                except Exception as e:
                    print(f"✗ Approach 3 failed: {e}")
                
                print("All approaches failed")
                return None
                
        finally:
            # Clean up
            if os.path.exists(temp_path):
                os.unlink(temp_path)
                
    except ImportError as e:
        print(f"MCAP not available: {e}")
        return None

if __name__ == "__main__":
    result = test_message_api()
    print(f"\nResult: {result}")
