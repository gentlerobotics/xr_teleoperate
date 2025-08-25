#!/usr/bin/env python3
"""
Test script for iPhone Image Server
Tests compatibility with existing image_client.py
"""

import time
import threading
import sys
import os

# Add parent directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from iphone_image_server import iPhoneImageServer
from image_client import ImageClient
import logging_mp

logging_mp.basic_config(level=logging_mp.INFO)
logger = logging_mp.get_logger(__name__)


def test_iphone_server_with_client():
    """
    Test that iPhone server works with existing image client
    """
    logger.info("=== iPhone Image Server Test ===")
    
    # Test configuration
    iphone_url = "http://192.168.5.148:4747/video"  # Default DroidCam URL
    server_port = 5556  # Use different port for testing
    test_duration = 10  # secondsa
    
    logger.info(f"Testing with iPhone URL: {iphone_url}")
    logger.info(f"Test duration: {test_duration} seconds")
    
    # Initialize iPhone server
    try:
        server = iPhoneImageServer(
            iphone_url=iphone_url,
            port=server_port,
            target_fps=30,
            unit_test=True  # Enable performance metrics
        )
        logger.info("iPhone server initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize iPhone server: {e}")
        logger.info("\nTroubleshooting tips:")
        logger.info("1. Make sure your iPhone is connected to the same WiFi network")
        logger.info("2. Install and start a camera app like DroidCam or EpocCam on your iPhone")
        logger.info("3. Check the iPhone's IP address and update the URL accordingly")
        logger.info("4. Make sure the camera app is streaming (you should see the stream URL in the app)")
        return False
    
    # Initialize image client to test reception
    client = ImageClient(
        image_show=True,  # Show received images
        server_address="127.0.0.1",  # Connect to local server
        port=server_port,
        Unit_Test=True  # Enable performance metrics
    )
    
    logger.info("Image client initialized")
    
    # Start server in separate thread
    server_thread = threading.Thread(target=server.send_process, daemon=True)
    server_thread.start()
    logger.info("iPhone server started")
    
    # Start client in separate thread
    client_thread = threading.Thread(target=client.receive_process, daemon=True)
    client_thread.start()
    logger.info("Image client started")
    
    # Let it run for test duration
    logger.info(f"Testing for {test_duration} seconds...")
    logger.info("You should see a window displaying iPhone camera feed")
    logger.info("Press 'q' in the image window to quit early")
    
    try:
        time.sleep(test_duration)
    except KeyboardInterrupt:
        logger.info("Test interrupted by user")
    
    # Stop client
    client.running = False
    
    logger.info("Test completed")
    logger.info("If you saw iPhone camera feed, the integration is working!")
    
    return True


def test_server_only():
    """
    Test just the iPhone server without client (for debugging)
    """
    logger.info("=== iPhone Server Only Test ===")
    
    iphone_url = input("Enter iPhone camera URL (or press Enter for default): ").strip()
    if not iphone_url:
        iphone_url = "http://192.168.1.100:4747/video"
    
    try:
        server = iPhoneImageServer(
            iphone_url=iphone_url,
            port=5557,  # Different port
            target_fps=30,
            unit_test=True
        )
        
        logger.info("Server initialized. Starting stream...")
        logger.info("Press Ctrl+C to stop")
        
        server.send_process()
        
    except Exception as e:
        logger.error(f"Server test failed: {e}")
        return False
    
    return True


def main():
    print("iPhone Image Server Test")
    print("========================")
    print("1. Test iPhone server with image client (full integration test)")
    print("2. Test iPhone server only (debugging)")
    print("3. Exit")
    
    while True:
        choice = input("\nSelect test (1-3): ").strip()
        
        if choice == "1":
            test_iphone_server_with_client()
            break
        elif choice == "2":
            test_server_only()
            break
        elif choice == "3":
            print("Exiting...")
            break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()