import sys
import cv2
import numpy as np
import time
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFrame, QTextEdit)
from PyQt6.QtCore import QThread, pyqtSignal, Qt, QTimer
from PyQt6.QtGui import QImage, QPixmap, QFont
from config import config
from modules.camera import Camera
from modules.face_tracker import FaceTracker
from modules.logger import ActivityLogger
from modules.face_identifier import FaceIdentifier

class CameraThread(QThread):
    frame_ready = pyqtSignal(np.ndarray)

    def __init__(self, camera_idx=0):
        super().__init__()
        self.camera_idx = camera_idx
        self.running = True

    def run(self):
        cap = cv2.VideoCapture(self.camera_idx)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.frame_width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.frame_height)
        while self.running:
            ok, frame = cap.read()
            if ok:
                frame = cv2.flip(frame, 1)
                self.frame_ready.emit(frame)
        cap.release()

    def stop(self):
        self.running = False
        self.wait()

class FaceApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Yuz Analiz ve Takip Sistemi")
        self.setFixedSize(1000, 700)
        self.setStyleSheet("""
            QMainWindow { background-color: #0f0f0f; }
            QWidget { color: #e0e0e0; font-family: 'Segoe UI', sans-serif; }
            QLabel#Title { font-size: 24px; font-weight: bold; color: #00ffcc; margin-bottom: 10px; }
            QFrame#StatusPanel { background-color: #1a1a1a; border-radius: 10px; border: 1px solid #333; }
            QPushButton { 
                background-color: #00ffcc; color: #000; font-weight: bold; 
                border-radius: 5px; padding: 10px; font-size: 14px;
            }
            QPushButton:hover { background-color: #00ccaa; }
            QTextEdit { background-color: #111; border: 1px solid #333; border-radius: 5px; color: #00ffcc; font-family: 'Consolas'; }
        """)

        self.face_tracker = FaceTracker()
        self.face_id = FaceIdentifier(config.known_faces_dir)
        self.logger = ActivityLogger()
        self.last_expression = None
        
        self.init_ui()
        
        self.thread = CameraThread(config.camera_index)
        self.thread.frame_ready.connect(self.update_frame)
        self.thread.start()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # Sol Panel (Video)
        video_panel = QVBoxLayout()
        title = QLabel("CANLI ANALIZ")
        title.setObjectName("Title")
        video_panel.addWidget(title)
        
        self.video_label = QLabel()
        self.video_label.setFixedSize(640, 480)
        self.video_label.setStyleSheet("background-color: #000; border-radius: 10px;")
        video_panel.addWidget(self.video_label)
        
        self.status_label = QLabel("Durum: Hazir")
        self.status_label.setStyleSheet("font-size: 18px; color: #ffcc00;")
        video_panel.addWidget(self.status_label)
        
        video_panel.addStretch()
        
        # Sag Panel (Loglar)
        log_panel = QVBoxLayout()
        log_panel.setContentsMargins(10, 0, 0, 0)
        
        log_title = QLabel("AKTIVITE LOGLARI")
        log_title.setStyleSheet("font-weight: bold; color: #999;")
        log_panel.addWidget(log_title)
        
        self.log_display = QTextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setFixedWidth(300)
        log_panel.addWidget(self.log_display)
        
        clear_btn = QPushButton("Loglari Temizle")
        clear_btn.clicked.connect(self.log_display.clear)
        log_panel.addWidget(clear_btn)
        
        main_layout.addLayout(video_panel)
        main_layout.addLayout(log_panel)

    def update_frame(self, frame):
        # Yuz Isleme
        face_results = self.face_tracker.process(frame)
        display_frame = frame.copy()
        
        if face_results and face_results.face_landmarks:
            current_name = self.face_id.identify(frame, face_results.face_landmarks[0])
            expr = self.face_tracker.get_expression()
            status_text = self.face_tracker.get_status_message(expr)
            
            full_status = f"{current_name}: {status_text}"
            self.status_label.setText(f"Durum: {full_status}")
            
            # Loglama
            if expr != self.last_expression and expr != "no_face":
                timestamp = time.strftime("%H:%M:%S")
                log_entry = f"[{timestamp}] {full_status}"
                self.log_display.append(log_entry)
                self.logger.log(full_status)
                self.last_expression = expr

            # Ekrana bilgi yaz (ASCII-safe display)
            # Turkish-to-ASCII map for CV2 display
            cv2_text = full_status.replace('ş', 's').replace('İ', 'I').replace('ı', 'i').replace('ğ', 'g').replace('ü', 'u').replace('ö', 'o').replace('ç', 'c').replace('Ş', 'S').replace('Ğ', 'G').replace('Ü', 'U').replace('Ö', 'O').replace('Ç', 'C')
            cv2.putText(display_frame, cv2_text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 204), 2)
        else:
            if self.last_expression != "no_face":
                self.log_display.append(f"[{time.strftime('%H:%M:%S')}] Yuz takibi kesildi.")
                self.last_expression = "no_face"
            self.status_label.setText("Durum: Yuz Tespit Edilemiyor")
            cv2.putText(display_frame, "YUZ TESPIT EDILEMIYOR", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        # Görüntüyü PyQt formatına çevir
        h, w, ch = display_frame.shape
        qt_img = QImage(display_frame.data.tobytes(), w, h, ch * w, QImage.Format.Format_BGR888)
        self.video_label.setPixmap(QPixmap.fromImage(qt_img))

    def closeEvent(self, event):
        self.thread.stop()
        event.accept()

def launch_gui():
    app = QApplication(sys.argv)
    window = FaceApp()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    launch_gui()
