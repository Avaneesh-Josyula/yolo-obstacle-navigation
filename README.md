# Vision-Based Obstacle Avoidance with YOLOv8

A camera-only navigation module for a small robot. Each webcam frame goes through **YOLOv8-nano**
object detection. The frame is split into **left, centre and right zones**, each detected object is
placed in a zone by the centre of its bounding box, and a simple decision tree turns the blocked zones
into a drive command. The command and zones are drawn live on the video.

## Decision logic

| Situation | Command |
|---|---|
| A person is detected anywhere | **HALT: Human Detected** (safety stop) |
| All three zones blocked | **HALT: All Paths Blocked** |
| Centre blocked, left clear | **Move Left** |
| Centre and left blocked, right clear | **Move Right** |
| Centre clear | **Move Forward** (the robot can pass between obstacles on either side) |

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python nav_system.py
```

It opens webcam 0 and shows the annotated video. Press `q` to quit. The `yolov8n.pt` weights are
downloaded automatically by Ultralytics on the first run.

## Next steps

- Send the command to motor controllers (for example over serial to an Arduino or ESP32)
- Use bounding-box size or a depth sensor so that only nearby obstacles block a zone
- Smooth commands over a few frames to avoid flicker between Left and Right
- Run on an embedded board (Raspberry Pi, Jetson Nano) and measure the frame rate
