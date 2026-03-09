import cv2

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Camera gagal dibuka")
    exit()

while True:

    ret, frame = cap.read()

    if not ret:
        print("Frame gagal")
        break

    cv2.imshow("TEST CAMERA", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()