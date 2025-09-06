#!/usr/bin/env python3
"""Test MCAP API to find the correct register_schema signature."""

import tempfile
import os

def test_mcap_api():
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
                
                # Approach 1: Three arguments (name, encoding, data)
                try:
                    sch_id1 = writer.register_schema("test", "json", b"")
                    print("✓ Approach 1 works: register_schema(name, encoding, data)")
                    return "approach1"
                except Exception as e:
                    print(f"✗ Approach 1 failed: {e}")
                
                # Approach 2: Schema object with id
                try:
                    sch_id2 = writer.register_schema(Schema(id=0, name="test", encoding="json", data=b""))
                    print("✓ Approach 2 works: register_schema(Schema(id=0, ...))")
                    return "approach2"
                except Exception as e:
                    print(f"✗ Approach 2 failed: {e}")
                
                # Approach 3: Schema object with auto-generated id
                try:
                    sch_id3 = writer.register_schema(Schema(name="test", encoding="json", data=b""))
                    print("✓ Approach 3 works: register_schema(Schema(...)) without id")
                    return "approach3"
                except Exception as e:
                    print(f"✗ Approach 3 failed: {e}")
                
                # Approach 4: Try with different parameter order
                try:
                    sch_id4 = writer.register_schema("json", "test", b"")
                    print("✓ Approach 4 works: register_schema(encoding, name, data)")
                    return "approach4"
                except Exception as e:
                    print(f"✗ Approach 4 failed: {e}")
                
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
    result = test_mcap_api()
    print(f"\nResult: {result}")
