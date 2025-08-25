import cv2
import zmq
import time
import struct
import numpy as np
from collections import deque
import logging_mp

logger_mp = logging_mp.get_logger(__name__, level=logging_mp.DEBUG)


class iPhoneImageServer:
    def __init__(self, iphone_url="http://192.168.1.100:4747/video", port=5555, target_fps=30, 
                 target_resolution=None, jpeg_quality=80, unit_test=False):
        """
        iPhone Image Server - Drop-in replacement for the original image server
        
        Args:
            iphone_url: URL to iPhone camera stream (e.g., from DroidCam, EpocCam)
            port: ZMQ port to bind to (should match original server, default 5555)
            target_fps: Target frames per second
            target_resolution: Tuple (width, height) to resize frames, None to keep original
            jpeg_quality: JPEG compression quality (0-100)
            unit_test: Enable performance metrics logging
        
        Common iPhone camera app URLs:
        - DroidCam: http://[iPhone-IP]:4747/video
        - EpocCam: http://[iPhone-IP]:8080/video
        - IP Webcam: http://[iPhone-IP]:8080/video
        """
        self.iphone_url = iphone_url
        self.port = port
        self.target_fps = target_fps
        self.target_resolution = target_resolution
        self.jpeg_quality = jpeg_quality
        self.unit_test = unit_test
        
        # Initialize video capture
        self.cap = None
        self._init_camera()
        
        # Set ZeroMQ context and socket
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.PUB)
        self.socket.bind(f"tcp://*:{self.port}")
        
        # Performance metrics
        if self.unit_test:
            self._init_performance_metrics()
            
        logger_mp.info(f"[iPhone Image Server] Server initialized with URL: {self.iphone_url}")
        logger_mp.info(f"[iPhone Image Server] Streaming on port {self.port}")
        logger_mp.info("[iPhone Image Server] Server started, waiting for client connections...")

    def _init_camera(self):
        """Initialize connection to iPhone camera stream"""
        try:
            logger_mp.info(f"[iPhone Image Server] Connecting to iPhone at: {self.iphone_url}")
            self.cap = cv2.VideoCapture(self.iphone_url)
            
            # Set buffer size to reduce latency
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            # Set target resolution if specified
            if self.target_resolution:
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.target_resolution[0])
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.target_resolution[1])
            
            # Test if we can read a frame
            if not self._test_camera_connection():
                raise Exception("Failed to read test frame from iPhone")
                
            # Log actual resolution
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            logger_mp.info(f"[iPhone Image Server] Camera resolution: {actual_width}x{actual_height}")
            
        except Exception as e:
            logger_mp.error(f"[iPhone Image Server] Failed to initialize camera: {e}")
            if self.cap:
                self.cap.release()
            self.cap = None
            raise

    def _test_camera_connection(self):
        """Test if we can successfully read frames from iPhone"""
        if self.cap is None:
            return False
            
        for attempt in range(3):
            ret, frame = self.cap.read()
            if ret and frame is not None:
                logger_mp.info(f"[iPhone Image Server] Successfully connected to iPhone camera")
                return True
            time.sleep(0.1)
            
        logger_mp.error(f"[iPhone Image Server] Failed to read frames from iPhone after 3 attempts")
        return False

    def _init_performance_metrics(self):
        """Initialize performance tracking metrics"""
        self.frame_count = 0
        self.time_window = 1.0
        self.frame_times = deque()
        self.start_time = time.time()
        self.connection_errors = 0

    def _update_performance_metrics(self, current_time):
        """Update performance metrics"""
        self.frame_times.append(current_time)
        while self.frame_times and self.frame_times[0] < current_time - self.time_window:
            self.frame_times.popleft()
        self.frame_count += 1

    def _print_performance_metrics(self, current_time):
        """Print performance metrics periodically"""
        if self.frame_count % 30 == 0:
            elapsed_time = current_time - self.start_time
            real_time_fps = len(self.frame_times) / self.time_window
            logger_mp.info(f"[iPhone Image Server] Real-time FPS: {real_time_fps:.2f}, "
                          f"Total frames: {self.frame_count}, "
                          f"Elapsed: {elapsed_time:.2f}s, "
                          f"Connection errors: {self.connection_errors}")

    def _reconnect_camera(self):
        """Attempt to reconnect to iPhone camera"""
        logger_mp.warning("[iPhone Image Server] Attempting to reconnect to iPhone...")
        
        if self.cap:
            self.cap.release()
            
        try:
            time.sleep(1)  # Brief delay before reconnection
            self._init_camera()
            logger_mp.info("[iPhone Image Server] Successfully reconnected to iPhone")
            return True
        except Exception as e:
            logger_mp.error(f"[iPhone Image Server] Reconnection failed: {e}")
            self.connection_errors += 1
            return False

    def get_frame(self):
        """Get a frame from iPhone camera with error handling"""
        if self.cap is None:
            return None
            
        ret, frame = self.cap.read()
        
        if not ret or frame is None:
            logger_mp.warning("[iPhone Image Server] Failed to read frame from iPhone")
            self.connection_errors += 1
            
            # Attempt reconnection
            if self._reconnect_camera():
                ret, frame = self.cap.read()
                if ret and frame is not None:
                    return frame
            return None
            
        # Resize frame if target resolution is specified
        if self.target_resolution and frame.shape[1::-1] != self.target_resolution:
            frame = cv2.resize(frame, self.target_resolution)
            
        return frame

    def _close(self):
        """Clean up resources"""
        if self.cap:
            self.cap.release()
        self.socket.close()
        self.context.term()
        logger_mp.info("[iPhone Image Server] Server has been closed")

    def send_process(self):
        """Main streaming loop - sends iPhone camera frames via ZMQ"""
        frame_interval = 1.0 / self.target_fps
        
        try:
            while True:
                start_time = time.time()
                
                # Get frame from iPhone
                frame = self.get_frame()
                if frame is None:
                    logger_mp.error("[iPhone Image Server] No frame available, skipping...")
                    time.sleep(0.1)  # Brief pause on error
                    continue
                
                # Validate frame dimensions
                if len(frame.shape) != 3 or frame.shape[2] != 3:
                    logger_mp.error(f"[iPhone Image Server] Invalid frame shape: {frame.shape}")
                    continue
                
                # Encode frame as JPEG (matching original server format)
                encode_params = [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality]
                ret, buffer = cv2.imencode('.jpg', frame, encode_params)
                
                if not ret:
                    logger_mp.error("[iPhone Image Server] Frame encoding failed")
                    continue
                
                # Send via ZMQ (same format as original server)
                jpg_bytes = buffer.tobytes()
                
                if self.unit_test:
                    # Add header with timestamp and frame ID (matches original server)
                    timestamp = time.time()
                    frame_id = self.frame_count
                    header = struct.pack('dI', timestamp, frame_id)  # 8-byte double, 4-byte unsigned int
                    message = header + jpg_bytes
                else:
                    message = jpg_bytes
                
                self.socket.send(message)
                
                # Performance tracking
                if self.unit_test:
                    current_time = time.time()
                    self._update_performance_metrics(current_time)
                    self._print_performance_metrics(current_time)
                
                # Frame rate control
                processing_time = time.time() - start_time
                sleep_time = max(0, frame_interval - processing_time)
                if sleep_time > 0:
                    time.sleep(sleep_time)
                    
        except KeyboardInterrupt:
            logger_mp.warning("[iPhone Image Server] Interrupted by user")
        except Exception as e:
            logger_mp.error(f"[iPhone Image Server] Unexpected error in send_process: {e}")
        finally:
            self._close()


def main():
    """Main function with example configurations"""
    import argparse
    
    parser = argparse.ArgumentParser(description='iPhone Image Server')
    parser.add_argument('--url', type=str, default='http://192.168.5.148:4747/video',
                       help='iPhone camera stream URL')
    parser.add_argument('--port', type=int, default=5555,
                       help='ZMQ port to bind to')
    parser.add_argument('--fps', type=int, default=30,
                       help='Target frames per second')
    parser.add_argument('--width', type=int, default=None,
                       help='Target frame width (optional)')
    parser.add_argument('--height', type=int, default=None,
                       help='Target frame height (optional)')
    parser.add_argument('--quality', type=int, default=80,
                       help='JPEG compression quality (0-100)')
    parser.add_argument('--test', action='store_true',
                       help='Enable performance testing')
    
    args = parser.parse_args()
    
    # Set target resolution if both width and height provided
    target_resolution = None
    if args.width and args.height:
        target_resolution = (args.width, args.height)
    
    try:
        server = iPhoneImageServer(
            iphone_url=args.url,
            port=args.port,
            target_fps=args.fps,
            target_resolution=target_resolution,
            jpeg_quality=args.quality,
            unit_test=args.test
        )
        server.send_process()
    except Exception as e:
        logger_mp.error(f"Failed to start server: {e}")


if __name__ == "__main__":
    main()