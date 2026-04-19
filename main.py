import cv2
import time
import numpy as np
import os
from config import config
from modules.camera import Camera
from modules.face_tracker import FaceTracker
from modules.logger import ActivityLogger
from modules.face_identifier import FaceIdentifier

def main():
    # Initialize components
    cam = Camera(config.camera_index, config.frame_width, config.frame_height)
    W, H = cam.get_size()
    
    face_tracker = FaceTracker()
    face_id = FaceIdentifier(config.known_faces_dir)
    logger = ActivityLogger()
    
    frame_times = []
    last_expression = None
    
    print("Yuz Takibi ve Ifade Tanimlama Uygulamasi Baslatildi.")
    print("Cikmak icin 'q' veya ESC tusuna basin.")
    
    window_name = "Yuz Ifadesi Takibi"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

    while True:
        t0 = time.time()
        frame = cam.read()
        if frame is None:
            print("HATA: Kamera karesi alinamadi.")
            break

        # Process faces
        status_text = ""
        current_name = "Bilinmeyen"
        
        face_results = face_tracker.process(frame)
        if face_results and face_results.face_landmarks:
            # Person identification (Pass landmarks for speed)
            current_name = face_id.identify(frame, face_results.face_landmarks[0])
            
            # Expression detection
            expr = face_tracker.get_expression()
            status_text = face_tracker.get_status_message(expr)
            
            # Logging logic
            log_msg = f"{current_name}: {status_text}"
            
            # Log on expression change or based on specific events
            if expr != last_expression and expr != "no_face":
                logger.log(log_msg)
                last_expression = expr

            # Draw results on frame
            for i, landmarks in enumerate(face_results.face_landmarks):
                # ASCII conversion for CV2 display
                cv2_text = log_msg.replace('ş', 's').replace('İ', 'I').replace('ı', 'i').replace('ğ', 'g').replace('ü', 'u').replace('ö', 'o').replace('ç', 'c').replace('Ş', 'S').replace('Ğ', 'G').replace('Ü', 'U').replace('Ö', 'O').replace('Ç', 'C')
                cv2.putText(frame, cv2_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        else:
            if last_expression != "no_face":
                logger.log("Yuz tespiti yok")
                last_expression = "no_face"
            cv2.putText(frame, "Yuz Tespit Edilemiyor", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        # FPS calculation
        frame_times.append(time.time() - t0)
        if len(frame_times) > 30:
            frame_times.pop(0)
        fps = 1.0 / (sum(frame_times) / len(frame_times) + 1e-12)
        cv2.putText(frame, f"FPS: {int(fps)}", (W - 100, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1)

        cv2.imshow(window_name, frame)

        # Keyboard controls
        key = cv2.waitKey(1) & 0xFF
        if key in (ord('q'), ord('Q'), 27):
            break

    cam.release()
    cv2.destroyAllWindows()
    face_tracker.close()
    print("Uygulama kapatildi.")

if __name__ == "__main__":
    print("Mod Seciniz:")
    print("1: Profesyonel Yuz Analizi GUI (PyQt6)")
    print("2: Sade Pencere (OpenCV)")
    choice = input("Seciminiz (Varsayilan 1): ")
    
    if choice == "2":
        main()
    else:
        from gui import launch_gui
        launch_gui()
