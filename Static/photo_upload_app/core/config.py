from pathlib import Path
from dataclasses import dataclass


@dataclass
class AppConfig:
    """Конфигурация приложения"""
    APP_TITLE = "Загрузка фото"
    WINDOW_SIZE = "600x400"
    SLIDER_WINDOW_SIZE = "960x1027"

    # Директории
    SAVE_DIRECTORY = "photos"
    CROP_DIRECTORY = "tenderloin"

    # Настройки изображений
    SUPPORTED_FORMATS = ["*.png" , "*.jpg" , "*.jpeg" , "*.gif" , "*.bmp" , "*.tiff"]
    MAX_DISPLAY_WIDTH = 920
    MAX_DISPLAY_HEIGHT = 900
    JPEG_QUALITY = 95

    # Настройки выделения
    MIN_SELECTION_SIZE = 10
    SELECTION_COLOR = "red"
    SELECTION_WIDTH = 2


class AppState:
    """Состояние приложения"""

    def __init__(self):
        self.selected_files = []
        self.current_file_index = 0
        self.selection_mode = False