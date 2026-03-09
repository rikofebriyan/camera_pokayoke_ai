import cv2
import numpy as np
from ultralytics import YOLO
from sklearn.metrics.pairwise import cosine_similarity

from old.teaching import register_step, get_teaching_data
from sequence_engine import SequenceEngine
from database import init_db, save_history


# load database
init_db()

# load YOLO model
model = YOLO("yolov8n-pose.pt")

# gunakan GPU
model.to("cuda")

sequence = SequenceEngine(max_step=10)

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("ERROR: Webcam tidak bisa dibuka")
    exit()

def extract_feature(results):

    feature = []

    if len(results[0].boxes) == 0:
        return None

    for box in results[0].boxes.xyxy:

        x1, y1, x2, y2 = box.tolist()

        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2

        feature.append(cx)
        feature.append(cy)

    return feature


def match_step(feature):

    data = get_teaching_data()

    if not data:
        return None, 0

    best_step = None
    best_score = 0

    for step in data:

        for sample in data[step]:

            score = cosine_similarity([feature], [sample])[0][0]

            if score > best_score:

                best_score = score
                best_step = step

    return best_step, best_score


print("Keyboard:")
print("1-9 = record teaching step")
print("q = quit")

cv2.namedWindow("Operator Cycle Monitor", cv2.WINDOW_NORMAL)


while True:

    ret, frame = cap.read()

    if not ret:
        print("ERROR: Frame tidak terbaca dari webcam")
        break
    frame = cv2.resize(frame, (640,480))

    # tampilkan webcam dulu supaya window muncul
    cv2.imshow("Operator Cycle Monitor", frame)
    cv2.waitKey(1)
    
        # debug kamera
    cv2.putText(
        frame,
        "Test",
        (20,30),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0,255,0),
        2
    )


    results = model.predict(frame, device=0, imgsz=640, verbose=False)


    annotated = results[0].plot()

    feature = extract_feature(results)

    detected_step = None
    confidence = 0

    if feature is not None:

        detected_step, confidence = match_step(feature)

        if confidence > 0.9:

            sequence.update(detected_step)

            save_history(detected_step, confidence)

            cv2.putText(
                annotated,
                f"STEP {detected_step} ({confidence:.2f})",
                (50, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2,
            )

    cv2.imshow("Operator Cycle Monitor", annotated)

    key = cv2.waitKey(1)

    if key == ord("q"):
        break

    if key in [ord(str(i)) for i in range(1, 10)]:

        step = chr(key)

        if feature is not None:

            register_step(step, feature)

            print(f"Teaching step {step}")

cap.release()
cv2.destroyAllWindows()
