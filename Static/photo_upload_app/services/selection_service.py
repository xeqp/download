from typing import Tuple , Optional
from photo_upload_app.models.photo_model import Selection


class SelectionService:
    """Сервис для работы с выделением областей"""

    def __init__(self):
        self.current_selection: Optional[Selection] = None

    def start_selection(self , x: int , y: int) -> Selection:
        """Начало выделения"""
        self.current_selection = Selection(x1=x , y1=y , x2=x , y2=y)
        return self.current_selection

    def update_selection(self , x: int , y: int) -> Selection:
        """Обновление выделения"""
        if self.current_selection:
            self.current_selection.x2 = x
            self.current_selection.y2 = y
        return self.current_selection

    def get_selection_coords(self) -> Tuple[int , int , int , int]:
        """Получение координат выделения"""
        if not self.current_selection:
            return None

        x1 = min(self.current_selection.x1 , self.current_selection.x2)
        y1 = min(self.current_selection.y1 , self.current_selection.y2)
        x2 = max(self.current_selection.x1 , self.current_selection.x2)
        y2 = max(self.current_selection.y1 , self.current_selection.y2)

        return (x1 , y1 , x2 , y2)

    def is_valid_selection(self , min_size: int = 10) -> bool:
        """Проверка валидности выделения"""
        if not self.current_selection:
            return False

        coords = self.get_selection_coords()
        width = coords[2] - coords[0]
        height = coords[3] - coords[1]

        return width >= min_size and height >= min_size

    def clear_selection(self):
        """Очистка выделения"""
        self.current_selection = None