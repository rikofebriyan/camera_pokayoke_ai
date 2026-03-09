from ultralytics import YOLO
import cv2

model = YOLO("yolov8n.pt")

cap = cv2.VideoCapture(0)

while True:

    ret, frame = cap.read()

    results = model(frame, device=0)

    annotated = results[0].plot()

    cv2.imshow("Operator Monitor", annotated)

    if cv2.waitKey(1) == 27:
        break
