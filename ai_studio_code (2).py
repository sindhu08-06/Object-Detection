import cv2
from ultralytics import YOLO

# 1. Load a pre-trained YOLO model (YOLOv8n is fastest for real-time)
model = YOLO('yolov8n.pt') 

# 2. Set up video input (0 for webcam, or 'path/to/video.mp4' for a file)
video_path = 0  
cap = cv2.VideoCapture(video_path)

if not cap.isOpened():
    print("Error: Could not open video source.")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # 3. Process frame: Detect & Track
    # .track() uses BoT-SORT by default, assigning persistent IDs across frames
    # persist=True ensures the tracker remembers objects from previous frames
    results = model.track(frame, persist=True, tracker="botsort.yaml")

    # 4. Extract and Draw detections
    if results[0].boxes.id is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy().astype(int)
        ids = results[0].boxes.id.cpu().numpy().astype(int)
        clss = results[0].boxes.cls.cpu().numpy().astype(int)
        confs = results[0].boxes.conf.cpu().numpy()

        for box, id, cls, conf in zip(boxes, ids, clss, confs):
            # Draw bounding box
            cv2.rectangle(frame, (box[0], box[1]), (box[2], box[3]), (0, 255, 0), 2)
            
            # Create label with Class and Tracking ID
            label = f"{model.names[cls]} ID:{id} {conf:.2f}"
            cv2.putText(frame, label, (box[0], box[1] - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    # 5. Display the output in real time
    cv2.imshow("Real-Time Object Tracking", frame)

    # Press 'q' to exit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()