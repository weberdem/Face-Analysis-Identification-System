from dataclasses import dataclass, field
from typing import List, Tuple

@dataclass
class AppConfig:
    # Kamera
    camera_index: int = 0
    frame_width: int = 640
    frame_height: int = 480
    target_fps: int = 30

    # Yüz Takibi
    enable_face_tracking: bool = True
    known_faces_dir: str = "known_faces"

    # Kayıt
    save_directory: str = "kayitlar"
    save_format: str = "png"

config = AppConfig()
