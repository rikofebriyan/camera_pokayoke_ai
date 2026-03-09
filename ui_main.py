from PyQt5.QtWidgets import *
from PyQt5.QtCore import *


class MainUI(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Operator Cycle AI")

        # fullscreen industrial
        self.resize(1400, 900)
        self.setMinimumSize(1000, 700)

        # =====================================================
        # TABS
        # =====================================================

        self.tabs = QTabWidget()

        self.monitorTab = QWidget()
        self.teachTab = QWidget()

        self.tabs.addTab(self.monitorTab, "AUTO MONITOR")
        self.tabs.addTab(self.teachTab, "TEACHING")

        mainLayout = QVBoxLayout()
        mainLayout.addWidget(self.tabs)

        self.setLayout(mainLayout)

        # =====================================================
        # AUTO MONITOR TAB
        # =====================================================

        self.video = QLabel()
        self.video.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.video.setAlignment(Qt.AlignCenter)
        self.video.setScaledContents(True)

        # STATUS LABELS

        self.status = QLabel("Mode : AUTO")
        self.gestureLabel = QLabel("Gesture : - ")
        self.confidenceLabel = QLabel("Confidence : -")
        self.stepLabel = QLabel("Step : 1")
        self.cycleTimeLabel = QLabel("Cycle Time : 0.00 s")

        # ANDON

        self.stepIndicator = QLabel("SYSTEM READY")
        self.stepIndicator.setAlignment(Qt.AlignCenter)
        self.stepIndicator.setFixedHeight(60)

        # STEP PROGRESS

        self.stepProgress = QHBoxLayout()

        self.stepDots = []

        for i in range(6):

            dot = QLabel("●")
            dot.setAlignment(Qt.AlignCenter)
            dot.setStyleSheet("font-size:30px;color:gray")

            self.stepDots.append(dot)

            self.stepProgress.addWidget(dot)

        # BUTTONS

        self.btnReset = QPushButton("Reset Cycle")
        self.btnPrev = QPushButton("Prev Step")
        self.btnNext = QPushButton("Next Step")

        # TERMINAL

        self.terminal = QTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setFixedHeight(180)

        # RIGHT PANEL

        rightPanel = QVBoxLayout()

        rightPanel.addWidget(self.status)
        rightPanel.addWidget(self.gestureLabel)
        rightPanel.addWidget(self.confidenceLabel)
        rightPanel.addWidget(self.stepLabel)
        rightPanel.addWidget(self.cycleTimeLabel)

        rightPanel.addSpacing(20)

        rightPanel.addWidget(self.stepIndicator)

        rightPanel.addSpacing(10)

        rightPanel.addLayout(self.stepProgress)

        rightPanel.addSpacing(20)

        rightPanel.addWidget(self.btnReset)
        rightPanel.addWidget(self.btnPrev)
        rightPanel.addWidget(self.btnNext)

        rightPanel.addStretch()

        # 2 COLUMN LAYOUT

        topLayout = QHBoxLayout()

        topLayout.addWidget(self.video, 7)
        topLayout.addLayout(rightPanel, 3)

        monitorLayout = QVBoxLayout()

        monitorLayout.addLayout(topLayout)
        monitorLayout.addWidget(self.terminal)

        self.monitorTab.setLayout(monitorLayout)

        # =====================================================
        # TEACHING TAB
        # =====================================================

        teachLayout = QVBoxLayout()

        # CAMERA

        self.videoTeach = QLabel()
        self.videoTeach.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.videoTeach.setAlignment(Qt.AlignCenter)
        self.videoTeach.setScaledContents(True)

        cameraLayout = QVBoxLayout()
        cameraLayout.addWidget(QLabel("Camera"))
        cameraLayout.addWidget(self.videoTeach)

        # =====================================================
        # REGISTER GESTURE
        # =====================================================

        gestureBox = QGroupBox("Register Gesture")

        gestureLayout = QVBoxLayout()

        # INPUT FIELD

        gestureLayout.addWidget(QLabel("Gesture Name"))

        self.gestureNameInput = QLineEdit()
        self.gestureNameInput.setPlaceholderText("example: ambil_part")

        gestureLayout.addWidget(self.gestureNameInput)

        # BUTTON ROW

        btnRow = QHBoxLayout()

        self.btnAddGesture = QPushButton("Add Gesture")
        self.btnAddGesture.setObjectName("addGesture")
        self.btnRemoveGesture = QPushButton("Remove Gesture")
        self.btnClearDataset = QPushButton("Clear Training")

        btnRow.addWidget(self.btnAddGesture)
        btnRow.addWidget(self.btnRemoveGesture)
        btnRow.addWidget(self.btnClearDataset)

        gestureLayout.addLayout(btnRow)

        self.gestureList = QListWidget()

        gestureLayout.addWidget(self.gestureList)

        # BUTTONS

        teachBtnLayout = QGridLayout()

        self.btnSave = QPushButton("Save Pose")
        self.btnTrain = QPushButton("Train AI")

        teachBtnLayout.addWidget(self.btnSave, 0, 0)
        teachBtnLayout.addWidget(self.btnTrain, 0, 1)

        gestureLayout.addLayout(teachBtnLayout)

        gestureBox.setLayout(gestureLayout)

        # =====================================================
        # PROCEDURE BUILDER
        # =====================================================

        procedureBox = QGroupBox("Procedure Order")

        procedureLayout = QVBoxLayout()

        self.procedureList = QListWidget()

        procedureLayout.addWidget(self.procedureList)

        procBtnLayout = QHBoxLayout()

        self.btnAddStep = QPushButton("Add Step")
        self.btnRemoveStep = QPushButton("Remove Step")

        procBtnLayout.addWidget(self.btnAddStep)
        procBtnLayout.addWidget(self.btnRemoveStep)

        procedureLayout.addLayout(procBtnLayout)

        self.btnSaveProcedure = QPushButton("Save Procedure")

        procedureLayout.addWidget(self.btnSaveProcedure)

        procedureBox.setLayout(procedureLayout)

        # =====================================================
        # TERMINAL TEACH
        # =====================================================

        self.terminalTeach = QTextEdit()
        self.terminalTeach.setReadOnly(True)
        self.terminalTeach.setFixedHeight(180)

        # =====================================================
        # 3 COLUMN LAYOUT
        # =====================================================

        topTeachLayout = QHBoxLayout()

        topTeachLayout.addLayout(cameraLayout, 6)
        topTeachLayout.addWidget(gestureBox, 2)
        topTeachLayout.addWidget(procedureBox, 2)

        teachLayout.addLayout(topTeachLayout)

        teachLayout.addWidget(QLabel("System Log"))
        teachLayout.addWidget(self.terminalTeach)

        self.teachTab.setLayout(teachLayout)

        # =====================================================
        # STYLE INDUSTRIAL
        # =====================================================

        self.setStyleSheet(
            """
            QPushButton#addGesture {
                background:#27ae60;
            }
            QTabWidget::pane {
                border:1px solid #444;
                background:#1e1e1e;
            }

            QTabBar::tab {
                background:#2b2b2b;
                color:white;
                padding:15px 20px;
                font-size:14px;
                font-weight:bold;
            }

            QTabBar::tab:selected {
                background:#34495e;
            }

            QTabBar::tab:hover {
                background:#3d566e;
            }
            
            QWidget {
                font-size:16px;
                background:#1e1e1e;
                color:white;
            }

            QLabel {
                font-weight:bold;
                font-size:18px;
            }

            QPushButton {
                height:45px;
                font-size:16px;
                background:#2c3e50;
                border-radius:6px;
            }

            QPushButton:hover {
                background:#34495e;
            }

            QListWidget {
                font-size:16px;
                background:#2b2b2b;
            }

            QTextEdit {
                background:black;
                color:lime;
                font-family:consolas;
            }

            QGroupBox {
                font-size:18px;
                font-weight:bold;
                border:1px solid gray;
                margin-top:10px;
            }

            QGroupBox:title {
                subcontrol-origin: margin;
                left:10px;
                padding:0 5px 0 5px;
            }
            """
        )
