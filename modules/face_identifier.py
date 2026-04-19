import cv2
import os
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

def _imread_unicode(path):
    """Windows'ta Turkce/Unicode yol destegi icin guvenli goruntu okuyucu."""
    try:
        arr = np.fromfile(path, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        return img
    except Exception:
        return None

class FaceIdentifier:
    """
    Cok Personelli Yuz Tanimlama Sistemi

    Klasor yapisi (onerilir - birden fazla foto destekler):
        known_faces/
            Ali/          <- Alt klasor = kisi ismi
                1.jpg
                2.jpg     <- Farkli acidan/isiktan fotograflar
            Ayse/
                foto.jpg

    Veya basit tek fotograf yapisi:
        known_faces/
            ali.jpg
            ayse.jpg
    """

    FACE_SIZE = 96      # Kiyas icin normalize yuz boyutu

    def __init__(self, known_faces_dir="known_faces", model_path='face_landmarker.task'):
        self.known_faces_dir = known_faces_dir
        self.model_path = model_path
        # {isim: [sig1, sig2, ...]}  -- her kisi icin tum imzalar
        self.person_signatures = {}

        if os.path.exists(self.model_path):
            self._init_detector()
            self.load_known_faces()
        else:
            print(f"[HATA] {self.model_path} bulunamadi!")

    # ------------------------------------------------------------------
    def _init_detector(self):
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            output_face_blendshapes=False,
            output_facial_transformation_matrixes=False,
            num_faces=1
        )
        self.detector = vision.FaceLandmarker.create_from_options(options)

    # ------------------------------------------------------------------
    def _detect_landmarks(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        res = self.detector.detect(mp_img)
        return res.face_landmarks[0] if res.face_landmarks else None

    # ------------------------------------------------------------------
    def _align_and_crop(self, frame, landmarks):
        """
        1. Yuz hizalama  : Goz ekseni yatay hale getirilir.
        2. Kirpma        : Yalnizca yuz bolgesi alinir.
        3. Normalize     : Gri ton + histogram esitleme + birim vektor.
        """
        h, w = frame.shape[:2]

        # Goz ic koseleri (Mediapipe 468 nokta modeli)
        L = landmarks[133]   # Sol goz ic
        R = landmarks[362]   # Sag goz ic
        lx, ly = L.x * w, L.y * h
        rx, ry = R.x * w, R.y * h

        # Basi dondurme acisi ve donusturme matrisi
        angle = float(np.degrees(np.arctan2(ry - ly, rx - lx)))
        cx, cy = (lx + rx) / 2, (ly + ry) / 2
        M = cv2.getRotationMatrix2D((cx, cy), angle, 1.0)
        aligned = cv2.warpAffine(frame, M, (w, h))

        # Landmark koordinatlarini da donustur (sinir kutusu icin)
        pts = np.array([[lm.x * w, lm.y * h] for lm in landmarks], dtype=np.float32)
        ones = np.ones((len(pts), 1), dtype=np.float32)
        pts_h = np.hstack([pts, ones])
        pts_rot = (M @ pts_h.T).T

        x1 = max(0, int(pts_rot[:, 0].min()) - int(w * 0.08))
        y1 = max(0, int(pts_rot[:, 1].min()) - int(h * 0.10))
        x2 = min(w, int(pts_rot[:, 0].max()) + int(w * 0.08))
        y2 = min(h, int(pts_rot[:, 1].max()) + int(h * 0.08))

        crop = aligned[y1:y2, x1:x2]
        if crop.size == 0:
            return None

        # Gri ton + yeniden boyutlandir + histogram esitleme (isik normalize)
        gray  = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
        rsz   = cv2.resize(gray, (self.FACE_SIZE, self.FACE_SIZE))
        eq    = cv2.equalizeHist(rsz)

        # Birim vektor
        flat = eq.astype(np.float32).flatten() / 255.0
        norm = np.linalg.norm(flat)
        return flat / norm if norm > 0 else flat

    # ------------------------------------------------------------------
    def _signature_from_file(self, path):
        img = _imread_unicode(path)
        if img is None:
            print(f"[UYARI] Okunamadi: {path}")
            return None
        lms = self._detect_landmarks(img)
        if lms is None:
            print(f"[UYARI] Yuz bulunamadi: {os.path.basename(path)}")
            return None
        return self._align_and_crop(img, lms)

    # ------------------------------------------------------------------
    def load_known_faces(self):
        print("[BILGI] Personel fotograflari yukleniyor...")
        if not os.path.exists(self.known_faces_dir):
            os.makedirs(self.known_faces_dir)
            print(f"[BILGI] '{self.known_faces_dir}' klasoru olusturuldu.")
            return

        def _add(name, path):
            sig = self._signature_from_file(path)
            if sig is not None:
                self.person_signatures.setdefault(name, []).append(sig)
                print(f"[OK]  {name:15s} <- {os.path.basename(path)}")

        # 1) Alt klasorler  -> known_faces/Ali/1.jpg  (birden cok foto destegi)
        for entry in os.scandir(self.known_faces_dir):
            if entry.is_dir():
                name = entry.name.capitalize()
                for f in sorted(os.scandir(entry.path), key=lambda x: x.name):
                    if f.name.lower().endswith((".jpg", ".jpeg", ".png")):
                        _add(name, f.path)

        # 2) Duz dosyalar -> known_faces/ali.jpg
        for f in sorted(os.scandir(self.known_faces_dir), key=lambda x: x.name):
            if f.is_file() and f.name.lower().endswith((".jpg", ".jpeg", ".png")):
                name = os.path.splitext(f.name)[0].capitalize()
                _add(name, f.path)

        total_photos = sum(len(v) for v in self.person_signatures.values())
        names_str    = ", ".join(sorted(self.person_signatures.keys()))
        print(f"[BILGI] {len(self.person_signatures)} personel | {total_photos} foto | Kayitlilar: {names_str}")

    # ------------------------------------------------------------------
    def identify(self, frame, landmarks=None):
        if not self.person_signatures:
            return "Kayitli Yok"

        # Mevcut karenin imzasi
        if landmarks is not None:
            cur = self._align_and_crop(frame, landmarks)
        else:
            lms = self._detect_landmarks(frame)
            cur = self._align_and_crop(frame, lms) if lms else None

        if cur is None:
            return "Bilinmeyen"

        # Her kisi icin en yuksek kosinus benzerligini al
        person_scores = {
            name: max(float(np.dot(cur, s)) for s in sigs)
            for name, sigs in self.person_signatures.items()
        }

        best_name  = max(person_scores, key=person_scores.get)
        best_score = person_scores[best_name]

        # Mutlak esik: Piksel bazli karsilastirmada 0.88 iyi bir deger
        THRESHOLD = 0.88
        if best_score < THRESHOLD:
            return "Bilinmeyen"

        # Birden fazla kisi varsa: fark yeterli mi kontrolu
        if len(person_scores) > 1:
            sorted_sc = sorted(person_scores.values(), reverse=True)
            if sorted_sc[0] - sorted_sc[1] < 0.005:
                return "Bilinmeyen"  # Sonuc belirsiz

        return best_name
