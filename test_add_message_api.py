#!/usr/bin/env python3
"""Test MCAP add_message API to find the correct signature."""

import tempfile
import os

def test_add_message_api():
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
                
                # Approach 1: Direct arguments
                try:
                    writer.add_message(ch_id, 1000, b"test", 1000)
                    print("✓ Approach 1 works: add_message(channel_id, log_time, data, publish_time)")
                    return "approach1"
                except Exception as e:
                    print(f"✗ Approach 1 failed: {e}")
                
                # Approach 2: Message object
                try:
                    msg = Message(
                        channel_id=ch_id,
                        log_time=1000,
                        publish_time=1000,
                        data=b"test",
                        sequence=0
                    )
                    writer.add_message(msg)
                    print("✓ Approach 2 works: add_message(Message(...))")
                    return "approach2"
                except Exception as e:
                    print(f"✗ Approach 2 failed: {e}")
                
                # Approach 3: Different argument order
                try:
                    writer.add_message(ch_id, 1000, 1000, b"test")
                    print("✓ Approach 3 works: add_message(channel_id, log_time, publish_time, data)")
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
    result = test_add_message_api()
    print(f"\nResult: {result}")
