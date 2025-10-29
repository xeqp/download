import os
import shutil
from pathlib import Path
from typing import List , Optional

from photo_upload_app.core.config import AppConfig


class FileService:
    """Сервис для работы с файлами"""

    def __init__(self):
        self.setup_directories()

    def setup_directories(self):
        """Создание необходимых директорий"""
        os.makedirs(AppConfig.SAVE_DIRECTORY , exist_ok=True)
        os.makedirs(AppConfig.CROP_DIRECTORY , exist_ok=True)

    def get_unique_filename(self , directory: str , base_name: str , extension: str) -> Path:
        """Генерация уникального имени файла"""
        counter = 1
        while True:
            if counter == 1:
                filename = f"{base_name}{extension}"
            else:
                filename = f"{base_name}_{counter}{extension}"

            path = Path(directory) / filename
            if not path.exists():
                return path
            counter += 1

    def save_file(self , source_path: Path , target_directory: str , filename: str) -> Path:
        """Сохранение файла"""
        extension = source_path.suffix
        target_path = self.get_unique_filename(target_directory , filename , extension)
        shutil.copy2(source_path , target_path)
        return target_path

    def save_cropped_image(self , image , filename: str) -> Path:
        """Сохранение обрезанного изображения"""
        extension = ".jpg"
        target_path = self.get_unique_filename(AppConfig.CROP_DIRECTORY , filename , extension)
        image.save(target_path , "JPEG" , quality=AppConfig.JPEG_QUALITY)
        return target_path