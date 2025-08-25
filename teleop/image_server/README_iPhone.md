# iPhone Image Server

A drop-in replacement for the original camera server that streams iPhone camera feed instead of robot cameras to your TeleVuer XR interface.

## Overview

The iPhone Image Server allows you to use your iPhone as the camera source for robot teleoperation instead of the robot's built-in cameras. This provides:

- **Better image quality** from iPhone's advanced camera
- **More flexible positioning** - iPhone can be handheld or mounted anywhere
- **Same interface** - works seamlessly with existing TeleVuer web interface
- **Zero changes** required to your existing control system

## How It Works

```
iPhone Camera App → iPhone Image Server (robot) → ZMQ Stream → Image Client → TeleVuer Web Interface
```

The iPhone Image Server:
1. Connects to iPhone's camera stream via HTTP
2. Captures frames using OpenCV
3. Encodes frames as JPEG
4. Streams via ZeroMQ (same as original server)
5. Maintains exact compatibility with existing system

## Setup Instructions

### Step 1: Install iPhone Camera App

Choose one of these camera apps on your iPhone:

**Recommended:**
- **DroidCam** (Free) - `http://[iPhone-IP]:4747/video`
- **EpocCam** (Paid) - `http://[iPhone-IP]:8080/video`

**Alternative:**
- **IP Webcam** - `http://[iPhone-IP]:8080/video`

### Step 2: Network Setup

1. Connect your iPhone to the same WiFi network as your robot
2. In the camera app, enable WiFi streaming mode
3. Note the IP address shown in the app (e.g., `192.168.1.100`)
4. The app will show the streaming URL (e.g., `http://192.168.1.100:4747/video`)

### Step 3: Test iPhone Connection

Run the test script to verify everything works:

```bash
cd /home/dan/GentleRobotics/xr_teleoperate/teleop/image_server
python test_iphone_server.py
```

Select option 1 for full integration test. You should see iPhone camera feed in a window.

### Step 4: Update Your Robot Configuration

Instead of running the original `image_server.py`, run the iPhone server:

```bash
# Instead of: python image_server.py
python iphone_image_server.py --url http://[YOUR_IPHONE_IP]:4747/video
```

### Step 5: Run Your Normal Control System

Everything else stays the same! Run your normal teleoperation:

```bash
python teleop_hand_and_arm.py [your normal arguments]
```

The TeleVuer web interface will now show iPhone camera feed instead of robot cameras.

## Usage Examples

### Basic Usage (DroidCam)
```bash
python iphone_image_server.py --url http://192.168.1.100:4747/video
```

### Custom Resolution
```bash
python iphone_image_server.py \
    --url http://192.168.1.100:4747/video \
    --width 1280 \
    --height 720 \
    --fps 30
```

### High Quality Stream
```bash
python iphone_image_server.py \
    --url http://192.168.1.100:4747/video \
    --quality 95 \
    --fps 60
```

### With Performance Monitoring
```bash
python iphone_image_server.py \
    --url http://192.168.1.100:4747/video \
    --test
```

## Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--url` | iPhone camera stream URL | `http://192.168.1.100:4747/video` |
| `--port` | ZMQ port to bind to | `5555` |
| `--fps` | Target frames per second | `30` |
| `--width` | Target frame width | Original |
| `--height` | Target frame height | Original |
| `--quality` | JPEG compression quality (0-100) | `80` |
| `--test` | Enable performance metrics | Disabled |

## Integration with Existing System

### No Changes Required

The iPhone server is designed as a drop-in replacement. No changes needed to:
- `teleop_hand_and_arm.py`
- `image_client.py`
- TeleVuer web interface
- Robot control systems
- Shared memory systems

### Switching Back to Robot Cameras

To switch back to robot cameras, simply:
1. Stop the iPhone server (`Ctrl+C`)
2. Start the original server: `python image_server.py`

## Troubleshooting

### Connection Issues

**Problem:** Cannot connect to iPhone
```
[ERROR] Failed to initialize camera: [Errno 61] Connection refused
```

**Solutions:**
1. Ensure iPhone camera app is running and streaming
2. Check iPhone IP address in the app
3. Verify iPhone and robot are on same WiFi network
4. Try different camera app (DroidCam vs EpocCam)
5. Test URL in web browser first: `http://[iPhone-IP]:4747/video`

### Frame Rate Issues

**Problem:** Low or inconsistent frame rate

**Solutions:**
1. Reduce target resolution: `--width 640 --height 480`
2. Lower JPEG quality: `--quality 60`
3. Check WiFi signal strength
4. Close other apps on iPhone
5. Ensure iPhone isn't in low power mode

### Image Quality Issues

**Problem:** Poor image quality

**Solutions:**
1. Increase JPEG quality: `--quality 95`
2. Ensure good lighting for iPhone camera
3. Clean iPhone camera lens
4. Try different iPhone camera app
5. Check for camera app quality settings

### Network Latency

**Problem:** Delayed video feed

**Solutions:**
1. Use 5GHz WiFi instead of 2.4GHz
2. Reduce frame rate: `--fps 20`
3. Move closer to WiFi router
4. Set lower resolution: `--width 640 --height 480`

## Advanced Configuration

### Multiple iPhone Streams

To use multiple iPhones (e.g., for stereo vision):

```bash
# Terminal 1 - Left iPhone
python iphone_image_server.py \
    --url http://192.168.1.100:4747/video \
    --port 5555

# Terminal 2 - Right iPhone  
python iphone_image_server.py \
    --url http://192.168.1.101:4747/video \
    --port 5556
```

### Custom Camera Apps

If using a different camera app, find the streaming URL format:
1. Start the app
2. Look for "HTTP" or "Web" streaming option
3. Note the IP and port shown
4. Format: `http://[IP]:[PORT]/video` or `http://[IP]:[PORT]/`

### Performance Optimization

For best performance:
- Use iPhone 12 or newer
- Use 5GHz WiFi
- Set iPhone to never sleep
- Close background apps on iPhone
- Use quality setting 70-90 for good balance
- Monitor with `--test` flag

## Technical Details

### Compatibility
- **ZMQ Protocol**: Maintains exact compatibility with original server
- **Image Format**: JPEG encoding, same as original
- **Network Protocol**: TCP, same port and message format
- **Frame Rate**: Configurable, default 30 FPS
- **Resolution**: Auto-detected or configurable

### Error Handling
- **Auto-reconnection**: Automatically reconnects if iPhone disconnects
- **Frame skipping**: Handles missed frames gracefully  
- **Connection monitoring**: Tracks connection errors and attempts
- **Graceful degradation**: Continues running even with temporary failures

### Performance Metrics
When enabled with `--test`, tracks:
- Real-time FPS
- Connection errors
- Frame processing time
- Network latency
- Total frames processed

## Support

### Common iPhone Camera Apps

| App | URL Format | Notes |
|-----|------------|--------|
| DroidCam | `http://[IP]:4747/video` | Free, reliable |
| EpocCam | `http://[IP]:8080/video` | Paid, high quality |
| IP Webcam | `http://[IP]:8080/video` | Android alternative |

### Getting iPhone IP Address

1. iPhone Settings → WiFi → (i) next to network name
2. Note "IP Address" field
3. Or check in camera app - usually displays IP

### Testing Connection

Test iPhone stream in web browser:
```
http://[iPhone-IP]:4747/video
```

You should see live camera feed if working correctly.

## Files Created

- `iphone_image_server.py` - Main iPhone server implementation
- `test_iphone_server.py` - Test script for verification
- `README_iPhone.md` - This documentation

## Next Steps

1. Set up iPhone with camera app
2. Test with `test_iphone_server.py`
3. Replace original image server with iPhone server
4. Enjoy improved camera feed in your XR interface!