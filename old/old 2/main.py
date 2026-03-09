# main.py

import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import *
from PyQt5.QtGui import *
from PyQt5.QtCore import *

from ultralytics import YOLO
import mediapipe as mp

from sequence_engine import SequenceEngine
from teaching_manager import save_step,get
import database

database.init()

model = YOLO("yolov8n-pose.pt")

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()

sequence = SequenceEngine()

cap = cv2.VideoCapture(0,cv2.CAP_DSHOW)

mode="AUTO"

current_feature=None


class App(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Operator Cycle Monitor")

        self.label=QLabel()

        self.btnTeach=QPushButton("Start Teaching")
        self.btnSave=QPushButton("Save Step")
        self.btnAuto=QPushButton("Start Auto Mode")
        self.btnReset=QPushButton("Reset Cycle")

        layout=QVBoxLayout()

        layout.addWidget(self.label)

        layout.addWidget(self.btnTeach)
        layout.addWidget(self.btnSave)
        layout.addWidget(self.btnAuto)
        layout.addWidget(self.btnReset)

        self.setLayout(layout)

        self.btnTeach.clicked.connect(self.start_teach)
        self.btnSave.clicked.connect(self.save_step)
        self.btnAuto.clicked.connect(self.start_auto)
        self.btnReset.clicked.connect(self.reset_cycle)

        self.timer=QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

    def start_teach(self):

        global mode

        mode="TEACH"

        print("Teaching mode")

    def start_auto(self):

        global mode

        mode="AUTO"

        print("Auto mode")

    def reset_cycle(self):

        sequence.current_step=1

    def save_step(self):

        global current_feature

        step=sequence.current_step

        if current_feature is not None:

            save_step(step,current_feature)

            print("Saved step",step)

    def update_frame(self):

        global current_feature

        ret,frame=cap.read()

        if not ret:
            return

        frame=cv2.resize(frame,(640,480))

        results=model(frame)

        annotated=results[0].plot()

        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)

        res=hands.process(rgb)

        if res.multi_hand_landmarks:

            for hand_landmarks in res.multi_hand_landmarks:

                feature=[]

                for lm in hand_landmarks.landmark:

                    feature.append(lm.x)
                    feature.append(lm.y)

                current_feature=feature

        image=QImage(
            annotated.data,
            annotated.shape[1],
            annotated.shape[0],
            QImage.Format_BGR888
        )

        self.label.setPixmap(QPixmap.fromImage(image))


app=QApplication(sys.argv)

window=App()

window.show()

sys.exit(app.exec_())