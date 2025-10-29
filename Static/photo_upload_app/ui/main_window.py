import tkinter as tk
from tkinter import ttk , filedialog , messagebox , simpledialog
from pathlib import Path

from photo_upload_app.core.config import AppConfig , AppState
from photo_upload_app.services.file_service import FileService
from photo_upload_app.services.image_service import ImageService
from photo_upload_app.ui.slider_window import SliderWindow


class MainWindow:
    """Главное окно приложения"""

    def __init__(self , root):
        self.root = root
        self.state = AppState()
        self.file_service = FileService()
        self.image_service = ImageService()
        self.slider_window = None

        self.setup_window()
        self.create_widgets()
        self.update_interface_state()

    def setup_window(self):
        """Настройка главного окна"""
        self.root.title(AppConfig.APP_TITLE)
        self.root.geometry(AppConfig.WINDOW_SIZE)
        self.root.resizable(False , False)

    def create_widgets(self):
        """Создание виджетов"""
        # Основной фрейм
        main_frame = ttk.Frame(self.root , padding="20")
        main_frame.pack(fill=tk.BOTH , expand=True)

        # Заголовок
        title_label = ttk.Label(main_frame , text="Загрузка фото" , font=("Arial" , 16 , "bold"))
        title_label.pack(pady=(0 , 20))

        # Область перетаскивания
        self.create_drop_area(main_frame)

        # Кнопки управления
        self.create_control_buttons(main_frame)

    def create_drop_area(self , parent):
        """Создание области перетаскивания"""
        self.drop_frame = ttk.LabelFrame(parent , text="Перетащите файлы сюда" , padding="20")
        self.drop_frame.pack(fill=tk.BOTH , expand=True , pady=(0 , 20))

        # Иконка
        self.drop_icon = tk.Label(self.drop_frame , text="📁" , font=("Arial" , 40))
        self.drop_icon.pack(pady=(20 , 10))

        # Инструкция
        instruction_text = ("Перетащите файлы сюда или нажмите кнопку ниже, чтобы выбрать их на компьютере.\n"
                            "Пока вы не опубликуете фото, доступ к ним будет ограничен.")
        instruction_label = ttk.Label(self.drop_frame , text=instruction_text , justify=tk.CENTER)
        instruction_label.pack(pady=(0 , 20))

        # Кнопка выбора файлов
        select_button = ttk.Button(self.drop_frame , text="Выбрать файлы" , command=self.select_files)
        select_button.pack(pady=(0 , 10))

    def create_control_buttons(self , parent):
        """Создание кнопок управления"""
        buttons_frame = ttk.Frame(parent)
        buttons_frame.pack(fill=tk.X , pady=(20 , 0))

        # Кнопка открытия слайдера
        self.slider_button = ttk.Button(
            buttons_frame ,
            text="Открыть слайдер" ,
            command=self.open_slider
        )
        self.slider_button.pack(side=tk.LEFT , padx=(0 , 10))

        # Кнопка конвертации
        self.convert_button = ttk.Button(
            buttons_frame ,
            text="Конвертировать в JPG" ,
            command=self.convert_to_jpg
        )
        self.convert_button.pack(side=tk.LEFT , padx=(0 , 10))

        # Кнопка загрузки
        self.upload_button = ttk.Button(
            buttons_frame ,
            text="Опубликовать фото" ,
            command=self.upload_photos
        )
        self.upload_button.pack(side=tk.RIGHT)

    def select_files(self):
        """Выбор файлов"""
        file_types = [
            ("Изображения" , " ".join(AppConfig.SUPPORTED_FORMATS)) ,
            ("Все файлы" , "*.*")
        ]

        filenames = filedialog.askopenfilenames(title="Выберите фото" , filetypes=file_types)

        if filenames:
            self.state.selected_files = [Path(f) for f in filenames]
            self.state.current_file_index = 0
            self.update_interface_state()

    def open_slider(self):
        """Открытие окна слайдера"""
        if not self.state.selected_files:
            messagebox.showwarning("Предупреждение" , "Сначала выберите фото для просмотра.")
            return

        self.slider_window = SliderWindow(self.root , self.state , self.file_service , self.image_service)

    def convert_to_jpg(self):
        """Конвертация в JPG"""
        if not self.state.selected_files:
            return

        current_path = self.state.selected_files[self.state.current_file_index]

        try:
            photo = self.image_service.load_image(current_path)
            output_path = current_path.parent / f"{current_path.stem}.jpg"

            self.image_service.convert_to_jpg(photo , output_path)
            self.state.selected_files[self.state.current_file_index] = output_path

            messagebox.showinfo("Успех" , f"Файл успешно конвертирован в JPG: {output_path.name}")

        except Exception as e:
            messagebox.showerror("Ошибка" , f"Не удалось конвертировать файл: {str(e)}")

    def upload_photos(self):
        """Загрузка фото"""
        if not self.state.selected_files:
            messagebox.showwarning("Предупреждение" , "Сначала выберите фото для загрузки.")
            return

        saved_files = []
        for file_path in self.state.selected_files:
            original_filename = file_path.stem

            new_filename = simpledialog.askstring(
                "Изменение названия фото" ,
                f"Введите новое название для файла {file_path.name}:" ,
                initialvalue=original_filename
            )

            if new_filename is None:
                continue

            if not new_filename.strip():
                new_filename = original_filename

            try:
                saved_path = self.file_service.save_file(
                    file_path ,
                    AppConfig.SAVE_DIRECTORY ,
                    new_filename
                )
                saved_files.append(saved_path.name)

            except Exception as e:
                messagebox.showerror("Ошибка" , f"Не удалось сохранить файл {file_path.name}: {str(e)}")

        if saved_files:
            files_text = "\n".join(f"- {f}" for f in saved_files)
            messagebox.showinfo(
                "Успех" ,
                f"Фото успешно сохранены в папку '{AppConfig.SAVE_DIRECTORY}'!\n\n{files_text}"
            )

            # Сброс состояния
            self.state.selected_files = []
            self.state.current_file_index = 0
            self.update_interface_state()

    def update_interface_state(self):
        """Обновление состояния интерфейса"""
        has_files = len(self.state.selected_files) > 0

        self.slider_button.configure(state="normal" if has_files else "disabled")
        self.convert_button.configure(state="normal" if has_files else "disabled")
        self.upload_button.configure(state="normal" if has_files else "disabled")