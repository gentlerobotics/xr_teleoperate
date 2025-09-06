#!/usr/bin/env python3
"""Test MCAP Channel API to find the correct constructor signature."""

import tempfile
import os

def test_channel_api():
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
                
                # First register a schema
                sch_id = writer.register_schema("test", "json", b"")
                
                # Approach 1: Direct register_channel with arguments
                try:
                    ch_id1 = writer.register_channel("/test", "json", sch_id)
                    print("✓ Approach 1 works: register_channel(topic, message_encoding, schema_id)")
                    return "approach1"
                except Exception as e:
                    print(f"✗ Approach 1 failed: {e}")
                
                # Approach 2: Direct register_channel with different order
                try:
                    ch_id2 = writer.register_channel("json", "/test", sch_id)
                    print("✓ Approach 2 works: register_channel(message_encoding, topic, schema_id)")
                    return "approach2"
                except Exception as e:
                    print(f"✗ Approach 2 failed: {e}")
                
                # Approach 3: Channel object with id and metadata
                try:
                    ch_id3 = writer.register_channel(
                        Channel(id=0, topic="/test", message_encoding="json", schema_id=sch_id, metadata={})
                    )
                    print("✓ Approach 3 works: register_channel(Channel(id, topic, message_encoding, schema_id, metadata))")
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
    result = test_channel_api()
    print(f"\nResult: {result}")
