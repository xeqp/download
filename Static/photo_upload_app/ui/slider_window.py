import tkinter as tk
from tkinter import ttk , messagebox , simpledialog
from typing import Optional

from photo_upload_app.core.config import AppConfig
from photo_upload_app.services.selection_service import SelectionService
from photo_upload_app.services.image_service import ImageService
from photo_upload_app.services.file_service import FileService


class SliderWindow:
    """Окно слайдера для просмотра и редактирования фото"""

    def __init__(self , parent , app_state , file_service: FileService , image_service: ImageService):
        self.parent = parent
        self.state = app_state
        self.file_service = file_service
        self.image_service = image_service
        self.selection_service = SelectionService()

        self.window = None
        self.canvas = None
        self.current_photo = None
        self.current_tk_image = None
        self.canvas_image = None
        self.selection_rect = None
        self.display_width = 0
        self.display_height = 0

        self.create_window()
        self.show_current_image()

    def create_window(self):
        """Создание окна слайдера"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("Просмотр фото")
        self.window.geometry(AppConfig.SLIDER_WINDOW_SIZE)
        self.window.resizable(False , False)

        # Основной фрейм
        slider_frame = ttk.Frame(self.window)
        slider_frame.pack(fill=tk.BOTH , expand=True , padx=20 , pady=20)

        # Canvas для изображения
        self.canvas = tk.Canvas(slider_frame , bg="white" , cursor="crosshair")
        self.canvas.pack(fill=tk.BOTH , expand=True)

        # Элементы управления
        self.create_controls(slider_frame)

        # Привязка клавиш
        self.window.bind('<Left>' , lambda e: self.previous_image())
        self.window.bind('<Right>' , lambda e: self.next_image())
        self.window.bind('<Escape>' , lambda e: self.window.destroy())
        self.window.focus_set()

    def create_controls(self , parent):
        """Создание элементов управления"""
        controls_frame = ttk.Frame(parent)
        controls_frame.pack(fill=tk.X , pady=20)

        # Кнопка "Назад"
        prev_button = ttk.Button(controls_frame , text="◀ Назад" , command=self.previous_image)
        prev_button.pack(side=tk.LEFT , padx=(0 , 10))

        # Информация о файле
        self.file_info = ttk.Label(controls_frame , text="" , font=("Arial" , 12))
        self.file_info.pack(side=tk.LEFT , expand=True)

        # Кнопка "Вперед"
        next_button = ttk.Button(controls_frame , text="Вперед ▶" , command=self.next_image)
        next_button.pack(side=tk.RIGHT , padx=(10 , 0))

        # Кнопка выделения области
        self.select_button = ttk.Button(
            controls_frame ,
            text="Выделить область" ,
            command=self.toggle_selection_mode
        )
        self.select_button.pack(side=tk.RIGHT , padx=(0 , 10))

        # Кнопка сохранения выделения
        self.save_selection_button = ttk.Button(
            controls_frame ,
            text="Сохранить выделение" ,
            command=self.save_selection ,
            state="disabled"
        )
        self.save_selection_button.pack(side=tk.RIGHT , padx=(0 , 10))

    def show_current_image(self):
        """Отображение текущего изображения"""
        if not self.state.selected_files or not self.window:
            return

        file_path = self.state.selected_files[self.state.current_file_index]

        try:
            # Загрузка и подготовка изображения
            photo = self.image_service.load_image(file_path)
            display_image = self.image_service.resize_image_for_display(
                photo , AppConfig.MAX_DISPLAY_WIDTH , AppConfig.MAX_DISPLAY_HEIGHT
            )
            tk_image = self.image_service.convert_to_tkinter_image(display_image)

            # Получаем фактические размеры отображаемого изображения
            self.display_width , self.display_height = display_image.size

            # Очистка canvas и отображение
            self.canvas.delete("all")

            # Центрируем изображение на Canvas
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()

            # Если canvas еще не отрисован, используем стандартные размеры
            if canvas_width < 10:
                canvas_width = AppConfig.MAX_DISPLAY_WIDTH
                canvas_height = AppConfig.MAX_DISPLAY_HEIGHT

            x_pos = canvas_width // 2
            y_pos = canvas_height // 2

            self.canvas_image = self.canvas.create_image(
                x_pos ,
                y_pos ,
                image=tk_image , anchor=tk.CENTER
            )

            self.current_photo = photo
            self.current_tk_image = tk_image  # Сохраняем ссылку

            # Обновление информации
            self.update_file_info()

            # Сброс выделения
            self.clear_selection()

        except Exception as e:
            messagebox.showerror("Ошибка" , f"Не удалось загрузить изображение: {str(e)}")

    def update_file_info(self):
        """Обновление информации о файле"""
        file_path = self.state.selected_files[self.state.current_file_index]
        filename = file_path.name
        width , height = self.current_photo.size

        info_text = f"{filename} ({self.state.current_file_index + 1}/{len(self.state.selected_files)}) - {width}x{height}"
        self.file_info.configure(text=info_text)

    def toggle_selection_mode(self):
        """Переключение режима выделения"""
        self.state.selection_mode = not self.state.selection_mode

        if self.state.selection_mode:
            self.select_button.configure(text="Отменить выделение")
            self.canvas.configure(cursor="crosshair")
            self.canvas.bind("<ButtonPress-1>" , self.start_selection)
            self.canvas.bind("<B1-Motion>" , self.update_selection)
            self.canvas.bind("<ButtonRelease-1>" , self.end_selection)
        else:
            self.select_button.configure(text="Выделить область")
            self.canvas.configure(cursor="")
            self.canvas.unbind("<ButtonPress-1>")
            self.canvas.unbind("<B1-Motion>")
            self.canvas.unbind("<ButtonRelease-1>")
            self.clear_selection()

    def start_selection(self , event):
        """Начало выделения"""
        if not self.state.selection_mode:
            return

        selection = self.selection_service.start_selection(event.x , event.y)

        if self.selection_rect:
            self.canvas.delete(self.selection_rect)

        self.selection_rect = self.canvas.create_rectangle(
            selection.x1 , selection.y1 , selection.x2 , selection.y2 ,
            outline=AppConfig.SELECTION_COLOR ,
            width=AppConfig.SELECTION_WIDTH ,
            dash=(4 , 2)
        )

    def update_selection(self , event):
        """Обновление выделения"""
        if self.state.selection_mode and self.selection_rect:
            self.selection_service.update_selection(event.x , event.y)
            coords = self.selection_service.get_selection_coords()

            if coords:
                self.canvas.coords(self.selection_rect , *coords)

    def end_selection(self , event):
        """Завершение выделения"""
        if self.selection_service.is_valid_selection(AppConfig.MIN_SELECTION_SIZE):
            self.save_selection_button.configure(state="normal")
        else:
            self.clear_selection()

    def clear_selection(self):
        """Очистка выделения"""
        if self.selection_rect:
            self.canvas.delete(self.selection_rect)
            self.selection_rect = None

        self.selection_service.clear_selection()
        self.save_selection_button.configure(state="disabled")

    def save_selection(self):
        """Сохранение выделенной области"""
        if not self.selection_service.is_valid_selection():
            return

        try:
            # Получение координат в системе изображения
            display_coords = self.selection_service.get_selection_coords()
            image_coords = self.convert_to_image_coordinates(display_coords)

            # Обрезка изображения
            cropped_image = self.image_service.crop_image(self.current_photo , image_coords)

            # Запрос имени файла
            original_filename = self.current_photo.filename
            filename_without_ext = self.current_photo.stem

            new_filename = simpledialog.askstring(
                "Сохранение выделенной области" ,
                "Введите название для выделенной области:" ,
                initialvalue=f"{filename_without_ext}_crop"
            )

            if new_filename is None:
                return

            if not new_filename.strip():
                new_filename = f"{filename_without_ext}_crop"

            # Сохранение
            saved_path = self.file_service.save_cropped_image(cropped_image , new_filename)

            messagebox.showinfo(
                "Успех" ,
                f"Выделенная область сохранена!\n\n"
                f"Файл: {saved_path.name}\n"
                f"Размер: {cropped_image.width}x{cropped_image.height}"
            )

            self.clear_selection()

        except Exception as e:
            messagebox.showerror("Ошибка" , f"Не удалось сохранить выделенную область: {str(e)}")

    def convert_to_image_coordinates(self , display_coords):
        """Конвертация координат отображения в координаты оригинального изображения"""
        if not self.current_photo:
            return display_coords

        # Получаем размеры оригинального изображения
        orig_width , orig_height = self.current_photo.size

        # Получаем позицию изображения на Canvas
        canvas_bbox = self.canvas.bbox(self.canvas_image)
        if not canvas_bbox:
            return display_coords

        # Вычисляем фактические координаты изображения на Canvas
        img_x1 , img_y1 , img_x2 , img_y2 = canvas_bbox
        img_display_width = img_x2 - img_x1
        img_display_height = img_y2 - img_y1

        # Вычисляем коэффициенты масштабирования
        scale_x = orig_width / img_display_width
        scale_y = orig_height / img_display_height

        # Конвертируем координаты относительно изображения
        x1 = int((display_coords[0] - img_x1) * scale_x)
        y1 = int((display_coords[1] - img_y1) * scale_y)
        x2 = int((display_coords[2] - img_x1) * scale_x)
        y2 = int((display_coords[3] - img_y1) * scale_y)

        # Ограничиваем координаты размерами оригинала
        x1 = max(0 , min(x1 , orig_width))
        y1 = max(0 , min(y1 , orig_height))
        x2 = max(0 , min(x2 , orig_width))
        y2 = max(0 , min(y2 , orig_height))

        # Убеждаемся, что координаты упорядочены
        x1 , x2 = min(x1 , x2) , max(x1 , x2)
        y1 , y2 = min(y1 , y2) , max(y1 , y2)

        return (x1 , y1 , x2 , y2)

    def previous_image(self):
        """Переход к предыдущему изображению"""
        if len(self.state.selected_files) > 1:
            self.state.current_file_index = (self.state.current_file_index - 1) % len(self.state.selected_files)
            self.show_current_image()

    def next_image(self):
        """Переход к следующему изображению"""
        if len(self.state.selected_files) > 1:
            self.state.current_file_index = (self.state.current_file_index + 1) % len(self.state.selected_files)
            self.show_current_image()