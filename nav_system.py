import cv2
from ultralytics import YOLO

# Load the lightweight model
model = YOLO('yolov8n.pt')

# Handle Video Input
cap = cv2.VideoCapture(0)

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("Failed to grab frame or end of video.")
        break

    height, width, _ = frame.shape
    
    # Define Spatial Zones (Left, Center, Right)
    left_boundary = width // 3
    right_boundary = 2 * (width // 3)

    # Object Detection
    results = model(frame, stream=True, verbose=False)

    # --- NEW: Initialize Zone Flags ---
    left_blocked = False
    center_blocked = False
    right_blocked = False
    emergency_stop = False

    for r in results:
        boxes = r.boxes
        for box in boxes:
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            cls_id = int(box.cls[0])

            # Emergency Stop Check
            if cls_id == 0:
                emergency_stop = True

            # Calculate Centroid (Cx, Cy)
            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)

            # --- NEW: Update Zone Flags based on obstacle location ---
            if cx < left_boundary:
                left_blocked = True
            elif cx > right_boundary:
                right_blocked = True
            else:
                center_blocked = True

            # Draw the bounding box and centroid
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            cv2.circle(frame, (cx, cy), 5, (0, 0, 255), -1)

    # --- NEW: Advanced Navigation Decision Tree ---
    if emergency_stop:
        command = "HALT: Human Detected"
        color = (0, 0, 255) # Red

    elif left_blocked and center_blocked and right_blocked:
        # All three zones have an obstacle
        command = "HALT: All Paths Blocked"
        color = (0, 0, 255) # Red

    elif center_blocked:
        # Center is blocked, we must evade
        if not left_blocked:
            command = "Move Left"
            color = (0, 255, 255) # Yellow
        elif not right_blocked:
            command = "Move Right"
            color = (0, 255, 255) # Yellow
            
    else:
        # If center is clear, just keep going forward
        # (Even if left/right are blocked, we can safely pass between them)
        command = "Move Forward"
        color = (0, 255, 0) # Green


    # --- Visualization UI ---
    cv2.line(frame, (left_boundary, 0), (left_boundary, height), (255, 0, 0), 2)
    cv2.line(frame, (right_boundary, 0), (right_boundary, height), (255, 0, 0), 2)
    cv2.putText(frame, f"CMD: {command}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    cv2.imshow("Robot Vision Navigation", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
