import cv2
import time

class Camera:
    def __init__(self, index=0, width=1280, height=720):
        self.cap = None

        # Windows'ta farkli backend'ler farkli bilgisayarlarda calisir.
        # Sirasi ile deniyoruz: Default -> MSMF -> DSHOW
        backends = [
            (cv2.CAP_ANY,  "Default"),
            (cv2.CAP_MSMF, "MSMF"),
            (cv2.CAP_DSHOW,"DSHOW"),
        ]

        for backend, name in backends:
            try:
                cap = cv2.VideoCapture(index, backend)
                if cap.isOpened():
                    ok, _ = cap.read()  # Gercekten kare alinabiiliyor mu test et
                    if ok:
                        self.cap = cap
                        print(f"[KAMERA] Acildi ({name} backend).")
                        break
                cap.release()
            except Exception:
                pass

        if self.cap is None:
            print("[HATA] Kamera acilamadi! Lutfen kameranin baska bir programda kullanilmadığından emin olun.")
            self.width, self.height = width, height
            return

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.width  = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"[KAMERA] Cozunurluk: {self.width}x{self.height}")


    def read(self):
        if self.cap is None or not self.cap.isOpened():
            return None
        ok, frame = self.cap.read()
        if not ok:
            return None
        return cv2.flip(frame, 1)

    def release(self):
        if self.cap:
            self.cap.release()

    def get_size(self):
        return self.width, self.height
