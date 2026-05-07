import os
import tempfile
import subprocess
import customtkinter as ctk
from PIL import Image

# Импортируем наши готовые модули
from modules.preprocessor import Preprocessor
from modules.nlp_parser import NLPParser
from modules.extractor import Extractor
from modules.exporter import PlantUMLExporter

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Генератор UML-диаграмм из текста")
        self.geometry("1000x600")
        
        # Инициализация конвейера (модель загрузится при старте)
        self.prep = Preprocessor()
        self.parser = NLPParser()
        self.extractor = Extractor()
        self.exporter = PlantUMLExporter()

        # Настройка сетки окна (2 колонки)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- Левая панель (Ввод текста) ---
        self.label_input = ctk.CTkLabel(self, text="Техническое задание (ТЗ):", font=("Arial", 16, "bold"))
        self.label_input.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="w")

        self.textbox = ctk.CTkTextbox(self, wrap="word", font=("Arial", 14))
        self.textbox.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # Вставим тестовый текст для удобства
        self.textbox.insert("0.0", "Система генерирует отчет. Зарегистрированный пользователь нажимает первую кнопку.")

        self.btn_analyze = ctk.CTkButton(self, text="Анализировать текст", command=self.run_pipeline, height=40)
        self.btn_analyze.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")

        # --- Правая панель (Вывод диаграммы) ---
        self.label_output = ctk.CTkLabel(self, text="Результат (UML):", font=("Arial", 16, "bold"))
        self.label_output.grid(row=0, column=1, padx=20, pady=(20, 5), sticky="w")

        self.image_label = ctk.CTkLabel(self, text="Здесь появится диаграмма")
        self.image_label.grid(row=1, column=1, rowspan=2, padx=20, pady=(0, 20), sticky="nsew")

    def run_pipeline(self):
        self.image_label.configure(text="Идет анализ и генерация...", image="")
        self.update()

        try:
            # 1. Получаем и очищаем текст
            raw_text = self.textbox.get("0.0", "end")
            clean_text = self.prep.process(raw_text)

            # 2. NLP Анализ
            doc = self.parser.parse(clean_text)

            # 3. Экстракция
            model = self.extractor.extract(doc)

            # 4. Генерация PlantUML кода
            puml_code = self.exporter.generate_puml(model)

            # 5. Рендеринг через локальный plantuml.jar
            self.render_image(puml_code)

        except Exception as e:
            self.image_label.configure(text=f"Ошибка: {str(e)}")

    def render_image(self, puml_code):
        # Создаем временный файл для передачи в PlantUML
        with tempfile.NamedTemporaryFile(delete=False, suffix=".puml", mode="w", encoding="utf-8") as tmp:
            tmp.write(puml_code)
            tmp_path = tmp.name

        try:
            # Запускаем генерацию PNG
            subprocess.run(['java', '-jar', 'plantuml.jar', '-tpng', tmp_path], check=True)
            
            # PlantUML сохраняет картинку с тем же именем, но расширением .png
            png_path = tmp_path.replace(".puml", ".png")
            
            # Загружаем картинку в интерфейс
            img = Image.open(png_path)
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))
            
            self.image_label.configure(image=ctk_img, text="")
            
        finally:
            # Подчищаем временные файлы
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

if __name__ == "__main__":
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")
    app = App()
    app.mainloop()