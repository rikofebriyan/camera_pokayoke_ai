import sys
import cv2
import joblib
import mediapipe as mp
from procedure_manager import load as load_procedure

import os
import pandas as pd
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtCore import QTimer, Qt

from ui_main import MainUI
from feature_extractor import extract_features
from teaching_manager import init_dataset, save_sample
from trainer import train_model
from sequence_engine import SequenceEngine
import database

from gesture_manager import load as load_gestures
from gesture_manager import add as add_gesture_file
from gesture_manager import remove as remove_gesture_file
import time

database.init()
init_dataset()

cycle_start_time = time.time()
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()

mp_drawing = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

mode = "AUTO"

current_feature = None

sequence = SequenceEngine()

procedure = load_procedure()

sequence.set_sequence(procedure)

gestures = load_gestures()

model = None

last_pred = None
stable_count = 0
stable_threshold = 5
gesture_lock = False
last_valid_gesture = None

teaching_burst = False
burst_remaining = 0
burst_label = None


class App(MainUI):

    def update_step_indicator(self):

        total = len(sequence.sequence)

        for i, dot in enumerate(self.stepDots):

            if i < sequence.index:
                dot.setStyleSheet("font-size:30px;color:lime")

            elif i == sequence.index:
                dot.setStyleSheet("font-size:30px;color:yellow")

            else:
                dot.setStyleSheet("font-size:30px;color:gray")

    def log(self, message):

        self.terminal.append(message)
        self.terminalTeach.append(message)

    def __init__(self):

        super().__init__()

        self.tabs.currentChanged.connect(self.tab_changed)

        gestures = load_gestures()

        for gid, name in gestures.items():

            self.gestureList.addItem(f"{gid} {name}")

        procedure = load_procedure()

        for i, gid in enumerate(procedure):

            item = self.gestureList.item(gid - 1)

            if item is None:
                self.log(f"Gesture {gid} not found in list")
                continue

            gesture_text = item.text()

            self.procedureList.addItem(f"Step {i+1} -> {gesture_text}")

        self.btnSave.clicked.connect(self.save_pose)
        self.btnTrain.clicked.connect(self.train_ai)
        self.btnReset.clicked.connect(self.reset_cycle)

        self.btnNext.clicked.connect(self.next_step)
        self.btnPrev.clicked.connect(self.prev_step)

        self.btnAddGesture.clicked.connect(self.add_gesture)
        self.btnRemoveGesture.clicked.connect(self.remove_gesture)
        self.btnClearDataset.clicked.connect(self.clear_dataset)
        self.btnAddStep.clicked.connect(self.add_step)
        self.btnRemoveStep.clicked.connect(self.remove_step)
        self.btnSaveProcedure.clicked.connect(self.save_procedure)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

        self.load_model()

    def tab_changed(self, index):

        global mode

        tab_name = self.tabs.tabText(index)

        if tab_name == "TEACHING":

            mode = "TEACH"

            self.status.setText("Mode: TEACHING")
            self.log("Teaching mode otomatis aktif")

        elif tab_name == "AUTO MONITOR":

            mode = "AUTO"

            self.status.setText("Mode: AUTO")
            self.log("Auto mode aktif")

    def load_model(self):

        global model

        try:
            model = joblib.load("model/pose_model.pkl")
        except:
            model = None

    def teach_mode(self):

        global mode

        mode = "TEACH"

        self.status.setText("Mode: TEACHING")

        self.log("Teaching mode aktif")

    def auto_mode(self):

        global mode

        mode = "AUTO"

        self.status.setText("Mode: AUTO")

        self.log("Auto mode aktif")

    def save_pose(self):

        global teaching_burst
        global burst_remaining
        global burst_label

        row = self.gestureList.currentRow()

        if row < 0:
            self.log("Select gesture first")
            return

        burst_label = row + 1

        burst_remaining = 20  # jumlah sample
        teaching_burst = True

        self.log("Burst capture started (20 samples)")

    def train_ai(self):

        self.log("Training AI...")

        train_model()

        self.load_model()

        self.log("Training selesai. Model siap digunakan.")

    def reset_cycle(self):

        global cycle_start_time

        sequence.reset()
        cycle_start_time = time.time()

        self.stepLabel.setText("Step: 1")

    def next_step(self):

        total = self.gestureList.count()

        if total == 0:
            return

        row = self.gestureList.currentRow()

        if row < total - 1:
            row += 1

        self.gestureList.setCurrentRow(row)

        self.stepLabel.setText(f"Gesture: {row+1}")

        self.log(f"Select gesture {row+1}")

    def prev_step(self):

        total = self.gestureList.count()

        if total == 0:
            return

        row = self.gestureList.currentRow()

        if row > 0:
            row -= 1

        self.gestureList.setCurrentRow(row)

        self.stepLabel.setText(f"Gesture: {row+1}")

        self.log(f"Select gesture {row+1}")

    def add_gesture(self):

        global gestures
        gestures = load_gestures()

        name = self.gestureNameInput.text()

        if name == "":
            return

        gid = add_gesture_file(name)

        self.gestureList.addItem(f"{gid} {name}")

        self.gestureNameInput.clear()

        self.log(f"Gesture {gid} registered : {name}")

    def add_step(self):

        item = self.gestureList.currentItem()

        if item is None:
            self.log("Select gesture first")
            return

        text = item.text()

        step = self.procedureList.count() + 1

        self.procedureList.addItem(f"Step {step} -> {text}")

        self.save_procedure()  # langsung simpan

        self.log(f"Procedure step {step} added")

    def remove_step(self):

        row = self.procedureList.currentRow()

        if row >= 0:

            self.procedureList.takeItem(row)

            self.save_procedure()  # update file

            self.log("Procedure step removed")

    def save_procedure(self):

        sequence_data = []

        for i in range(self.procedureList.count()):

            text = self.procedureList.item(i).text()

            gesture_id = int(text.split()[3])

            sequence_data.append(gesture_id)

        from procedure_manager import save

        save(sequence_data)

        sequence.set_sequence(sequence_data)

        self.log("Procedure saved")

    def remove_gesture(self):

        global gestures
        gestures = load_gestures()

        row = self.gestureList.currentRow()

        if row < 0:
            self.log("Select gesture to remove")
            return

        text = self.gestureList.item(row).text()
        gesture_id = int(text.split()[0])

        # hapus dari UI
        self.gestureList.takeItem(row)

        # hapus dari gestures.json
        remove_gesture_file(gesture_id)

        self.log(f"Gesture {gesture_id} removed")

        # hapus data training gesture tersebut
        try:

            df = pd.read_csv("data/dataset.csv")

            df = df[df["label"] != gesture_id]

            df.to_csv("data/dataset.csv", index=False)

            self.log("Training samples removed")

        except:
            self.log("Dataset not found")

    def clear_dataset(self):

        if os.path.exists("data/dataset.csv"):

            df = pd.read_csv("data/dataset.csv")

            df = df.iloc[0:0]

            df.to_csv("data/dataset.csv", index=False)

            self.log("All training data cleared")

        else:

            self.log("Dataset file not found")

    def update_frame(self):

        global current_feature
        global last_pred
        global stable_count
        global gesture_lock
        global last_valid_gesture
        global cycle_start_time

        cycle_time = time.time() - cycle_start_time
        self.cycleTimeLabel.setText(f"Cycle Time : {cycle_time:.2f} s")

        ret, frame = cap.read()

        if not ret:
            return

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        result = hands.process(rgb)
        pose_result = pose.process(rgb)

        if mode == "TEACH":

            cv2.putText(
                frame,
                "TEACHING MODE",
                (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 0, 0),
                3,
            )

            cv2.putText(
                frame,
                "Press SAVE to capture gesture",
                (10, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 255, 0),
                2,
            )

        if pose_result.pose_landmarks and mode == "TEACH":

            mp_drawing.draw_landmarks(
                frame, pose_result.pose_landmarks, mp_pose.POSE_CONNECTIONS
            )

        if result.multi_hand_landmarks:

            for hand in result.multi_hand_landmarks:

                if mode == "TEACH":

                    mp_drawing.draw_landmarks(
                        frame,
                        hand,
                        mp_hands.HAND_CONNECTIONS,
                        mp_drawing.DrawingSpec(
                            color=(0, 255, 0), thickness=2, circle_radius=4
                        ),
                        mp_drawing.DrawingSpec(color=(255, 0, 0), thickness=2),
                    )

                feature = extract_features(hand.landmark, pose_result.pose_landmarks)

                current_feature = feature

                # ================================
                # BURST DATASET CAPTURE
                # ================================

                global teaching_burst
                global burst_remaining
                global burst_label

                if mode == "TEACH" and teaching_burst and current_feature is not None:

                    save_sample(burst_label, current_feature)

                    burst_remaining -= 1

                    cv2.putText(
                        frame,
                        f"CAPTURE {20-burst_remaining}/20",
                        (10, 160),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 255, 0),
                        2,
                    )

                    if burst_remaining <= 0:

                        teaching_burst = False

                        self.log("Burst capture completed (20 samples)")

            if mode == "AUTO" and model is not None:

                pred = int(model.predict([feature])[0])

                # confidence
                if hasattr(model, "predict_proba"):
                    conf = max(model.predict_proba([feature])[0])
                else:
                    conf = 0

                gesture_name = gestures.get(str(pred))

                if gesture_name is None:
                    gesture_name = f"Gesture {pred}"

                self.gestureLabel.setText(f"Gesture : {gesture_name} ({pred})")
                self.confidenceLabel.setText(f"Confidence : {conf:.2f}")

                if pred == last_pred:
                    stable_count += 1
                else:
                    last_pred = pred
                    stable_count = 1
                # jika gesture berubah, unlock
                if pred != last_valid_gesture:
                    gesture_lock = False

                cv2.putText(
                    frame,
                    f"Current : {gesture_name}",
                    (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 255, 0),
                    2,
                )
                cv2.putText(
                    frame,
                    f"Conf : {conf:.2f}",
                    (10, 75),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 255),
                    2,
                )

                cv2.putText(
                    frame,
                    f"Stable {stable_count}/{stable_threshold}",
                    (10, 110),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (255, 255, 255),
                    2,
                )

                # tampilkan step yang sedang ditunggu
                if len(sequence.sequence) > 0:

                    expected = sequence.sequence[sequence.index]
                    expected_name = gestures.get(str(expected), f"Gesture {expected}")

                    self.stepLabel.setText(
                        f"Step : {sequence.index+1} ({expected_name})"
                    )

                    text = f"WAIT STEP : {expected_name}"
                    (text_w, text_h), _ = cv2.getTextSize(
                        text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2
                    )

                    cv2.putText(
                        frame,
                        text,
                        (frame.shape[1] - text_w - 20, 40),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.8,
                        (0, 255, 255),
                        2,
                    )

                if stable_count >= stable_threshold:

                    # jika gesture sama dengan sebelumnya, ignore tapi tetap lanjut render frame
                    if gesture_lock and pred == last_valid_gesture:
                        pass
                    else:
                        last_valid_gesture = pred
                        gesture_lock = True

                        result = sequence.update(pred)
                        self.update_step_indicator()

                        self.log(f"Gesture detected {pred}")

                        stable_count = 0

                        if result == "STEP_OK":
                            self.log("Step OK")
                            self.stepIndicator.setText("STEP OK")
                            self.stepIndicator.setStyleSheet(
                                "background:#27ae60;color:white"
                            )

                            self.update_step_indicator()

                        elif result == "CYCLE_COMPLETE":

                            self.log("Cycle Complete")

                            self.stepIndicator.setText("CYCLE COMPLETE")
                            self.stepIndicator.setStyleSheet(
                                "background:green;color:white"
                            )

                            sequence.reset()

                            cycle_start_time = time.time()

                            self.update_step_indicator()

                        elif result == "STEP_ERROR":

                            self.log("STEP ERROR")
                            self.stepIndicator.setText("STEP ERROR")
                            self.stepIndicator.setStyleSheet(
                                "background:red;color:white"
                            )

                            cv2.putText(
                                frame,
                                "STEP ERROR",
                                (200, 200),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                2,
                                (0, 0, 255),
                                4,
                            )
        # tampilkan status jika gesture masih terkunci
        if gesture_lock:

            text = "WAIT CHANGE GESTURE"
            (text_w, text_h), _ = cv2.getTextSize(
                text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2
            )

            cv2.putText(
                frame,
                text,
                (frame.shape[1] - text_w - 20, frame.shape[0] - 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2,
            )

        image = QImage(frame.data, frame.shape[1], frame.shape[0], QImage.Format_BGR888)

        pix = QPixmap.fromImage(image)

        self.video.setPixmap(
            pix.scaled(self.video.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        )

        self.videoTeach.setPixmap(
            pix.scaled(
                self.videoTeach.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
        )


app = QApplication(sys.argv)

window = App()

window.show()

sys.exit(app.exec_())
