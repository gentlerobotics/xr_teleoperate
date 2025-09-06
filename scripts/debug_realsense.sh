#!/bin/bash

echo "=== Checking for processes using camera ==="
ps aux | grep -E 'realsense|camera|video' | grep -v grep

echo -e "\n=== Checking video devices ==="
ls -la /dev/video*

echo -e "\n=== Checking what's using video devices ==="
for device in /dev/video*; do
    echo "Checking $device:"
    lsof $device 2>/dev/null
done

echo -e "\n=== Checking kernel modules ==="
lsmod | grep -E 'uvc|video'

echo -e "\n=== Checking v4l2 devices ==="
v4l2-ctl --list-devices

echo -e "\n=== Testing RealSense with Python ==="
python3 -c "
import pyrealsense2 as rs
try:
    ctx = rs.context()
    devices = ctx.query_devices()
    print(f'Found {len(devices)} RealSense devices')
    for i, dev in enumerate(devices):
        print(f'Device {i}: {dev.get_info(rs.camera_info.serial_number)}')
        
    # Try to start a simple pipeline
    pipeline = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
    pipeline.start(config)
    print('Successfully started pipeline!')
    pipeline.stop()
except Exception as e:
    print(f'Error: {e}')
"
