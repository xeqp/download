from PIL import Image , ImageTk
from pathlib import Path
from typing import Tuple , Optional
import tkinter as tk

from photo_upload_app.core.config import AppConfig
from photo_upload_app.models.photo_model import Photo


class ImageService:
    """Сервис для работы с изображениями"""

    @staticmethod
    def load_image(file_path: Path) -> Optional[Photo]:
        """Загрузка изображения"""
        try:
            original_image = Image.open(file_path)
            return Photo(file_path=file_path , original_image=original_image)
        except Exception as e:
            raise Exception(f"Не удалось загрузить изображение: {str(e)}")

    @staticmethod
    def resize_image_for_display(photo: Photo , max_width: int , max_height: int) -> Image.Image:
        """Масштабирование изображения для отображения"""
        if not photo.original_image:
            raise ValueError("Нет оригинального изображения")

        img_width , img_height = photo.original_image.size
        ratio = min(max_width / img_width , max_height / img_height)

        new_size = (int(img_width * ratio) , int(img_height * ratio))
        return photo.original_image.resize(new_size , Image.Resampling.LANCZOS)

    @staticmethod
    def convert_to_tkinter_image(pil_image: Image.Image) -> ImageTk.PhotoImage:
        """Конвертация PIL Image в Tkinter PhotoImage"""
        return ImageTk.PhotoImage(pil_image)

    @staticmethod
    def convert_to_jpg(photo: Photo , output_path: Path) -> Path:
        """Конвертация изображения в JPG"""
        image = photo.original_image

        # Конвертируем в RGB если нужно
        if image.mode in ('RGBA' , 'LA' , 'P'):
            background = Image.new('RGB' , image.size , (255 , 255 , 255))
            if image.mode == 'P':
                image = image.convert('RGBA')
            background.paste(image , mask=image.split()[-1] if image.mode == 'RGBA' else None)
            image = background

        image.save(output_path , "JPEG" , quality=AppConfig.JPEG_QUALITY)
        return output_path

    @staticmethod
    def crop_image(photo: Photo , coords: Tuple[int , int , int , int]) -> Image.Image:
        """Обрезка изображения по координатам"""
        return photo.original_image.crop(coords)