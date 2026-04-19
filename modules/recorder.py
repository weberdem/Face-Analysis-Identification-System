import cv2
import os
from datetime import datetime

class VideoRecorder:
    def __init__(self, output_dir="kayitlar", fps=30, size=(1280, 720)):
        self.output_dir = output_dir
        self.fps = fps
        self.size = size
        self.writer = None
        self.is_recording = False
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def toggle(self):
        if self.is_recording:
            self.stop()
        else:
            self.start()

    def start(self):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(self.output_dir, f"cizim_{timestamp}.mp4")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.writer = cv2.VideoWriter(filename, fourcc, self.fps, self.size)
        self.is_recording = True
        print(f"Kayıt başladı: {filename}")

    def write(self, frame):
        if self.is_recording and self.writer:
            self.writer.write(frame)

    def stop(self):
        if self.writer:
            self.writer.release()
            self.writer = None
        self.is_recording = False
        print("Kayıt durduruldu.")
