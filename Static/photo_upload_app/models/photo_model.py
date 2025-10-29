from dataclasses import dataclass
from pathlib import Path
from typing import Optional , Tuple
from PIL import Image


@dataclass
class Photo:
    """Модель фотографии"""
    file_path: Path
    original_image: Optional[Image.Image] = None
    display_image: Optional[Image.Image] = None

    @property
    def filename(self) -> str:
        return self.file_path.name

    @property
    def stem(self) -> str:
        return self.file_path.stem

    @property
    def size(self) -> Tuple[int , int]:
        return self.original_image.size if self.original_image else (0 , 0)


@dataclass
class Selection:
    """Модель выделенной области"""
    x1: int
    y1: int
    x2: int
    y2: int
    display_coords: Tuple[float , float , float , float] = None