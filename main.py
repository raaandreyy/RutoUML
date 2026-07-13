import os
import shutil
import tempfile
import subprocess
import tkinter as tk
import customtkinter as ctk
from customtkinter import filedialog
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

# Импортируем модули
from modules.preprocessor import Preprocessor
from modules.nlp_parser import NLPParser
from modules.extractor import Extractor
from modules.exporter import PlantUMLExporter, XMIExporter

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("RUtoUML")
        self.geometry("1100x650")
        
        # Инициализация конвейера
        self.prep = Preprocessor()
        self.parser = NLPParser()
        self.extractor = Extractor()
        self.puml_exporter = PlantUMLExporter()
        self.xmi_exporter = XMIExporter()

        self.current_model = None
        self.current_puml = None
        self.current_png_path = None
        self.tk_img = None  # Ссылка на картинку для Canvas

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

       # ЛЕВАЯ ПАНЕЛЬ (Ввод текста)
        self.label_input = ctk.CTkLabel(self, text="Ваш текст:", font=("Arial", 16, "bold"))
        self.label_input.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="w")

        self.btn_load_file = ctk.CTkButton(
            self,
            text="Выбрать файл (.txt, .docx)", 
            command=self.load_file_event,
            fg_color="transparent",
            border_width=1,
            text_color=("gray10", "#DCE4EE")
        )
        self.btn_load_file.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="e") 

        self.textbox = ctk.CTkTextbox(self, wrap="word", font=("Arial", 14))
        self.textbox.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        self.textbox.bind("<Control-v>", self.paste_text)
        self.textbox.bind("<Control-V>", self.paste_text)
        try:
            self.textbox.bind("<Control-KeyPress-Cyrillic_em>", self.paste_text)
            self.textbox.bind("<Control-KeyPress-Cyrillic_EM>", self.paste_text)
        except Exception:
            pass

        self.btn_analyze = ctk.CTkButton(self, text="Анализировать текст", command=self.run_pipeline, height=40)
        self.btn_analyze.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")

        # ПРАВАЯ ПАНЕЛЬ (Вывод диаграммы)
        self.label_output = ctk.CTkLabel(self, text="Результат (UML):", font=("Arial", 16, "bold"))
        self.label_output.grid(row=0, column=1, padx=20, pady=(20, 5), sticky="w")

        self.combo_type = ctk.CTkComboBox(self, values=["Диаграмма классов", "Диаграмма прецедентов"], width=200)
        self.combo_type.grid(row=0, column=1, padx=20, pady=(20, 5), sticky="e")

        # ФИКС КАРТИНКИ: Полноценный 2D-Canvas с двумя скроллбарами
        self.image_frame = ctk.CTkFrame(self, fg_color=("gray85", "gray20"), corner_radius=10)
        self.image_frame.grid(row=1, column=1, padx=20, pady=(0, 20), sticky="nsew")
        self.image_frame.grid_rowconfigure(0, weight=1)
        self.image_frame.grid_columnconfigure(0, weight=1)

        # Создаем холст
        self.canvas = tk.Canvas(self.image_frame, bg="#EBEBEB", highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=(10, 0), pady=(10, 0))

        # Вертикальный ползунок
        self.v_scroll = ctk.CTkScrollbar(self.image_frame, orientation="vertical", command=self.canvas.yview)
        self.v_scroll.grid(row=0, column=1, sticky="ns", padx=5, pady=(10, 0))

        # Горизонтальный ползунок
        self.h_scroll = ctk.CTkScrollbar(self.image_frame, orientation="horizontal", command=self.canvas.xview)
        self.h_scroll.grid(row=1, column=0, sticky="ew", padx=(10, 0), pady=5)

        # Привязываем ползунки к холсту
        self.canvas.configure(yscrollcommand=self.v_scroll.set, xscrollcommand=self.h_scroll.set)

        # ПАНЕЛЬ ЭКСПОРТА
        self.export_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.export_frame.grid(row=2, column=1, padx=20, pady=(0, 20), sticky="ew")
        self.export_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.btn_png = ctk.CTkButton(self.export_frame, text="💾 Сохранить PNG", command=self.export_png, state="disabled", fg_color="seagreen")
        self.btn_png.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        self.btn_svg = ctk.CTkButton(self.export_frame, text="💾 Сохранить SVG", command=self.export_svg, state="disabled", fg_color="seagreen")
        self.btn_svg.grid(row=0, column=1, padx=5, sticky="ew")

        self.btn_xmi = ctk.CTkButton(self.export_frame, text="📄 Экспорт XMI", command=self.export_xmi, state="disabled", fg_color="chocolate")
        self.btn_xmi.grid(row=0, column=2, padx=(5, 0), sticky="ew")

    # Функция вставки текста
    def paste_text(self, event):
        try:
            text = self.clipboard_get()
            self.textbox.insert("insert", text)
            return "break"
        except:
            pass

    def load_file_event(self):
        filepath = filedialog.askopenfilename(
            title="Выберите файл спецификации",
            filetypes=[("Text files", "*.txt"), ("Word documents", "*.docx"), ("All files", "*.*")]
        )
        if not filepath:
            return

        try:
            text = ""
            if filepath.endswith('.txt'):
                with open(filepath, 'r', encoding='utf-8') as f:
                    text = f.read()
            elif filepath.endswith('.docx'):
                import docx
                doc = docx.Document(filepath)
                text = '\n'.join([para.text for para in doc.paragraphs])

            # Вставляем текст в окно
            self.textbox.delete("1.0", "end") 
            self.textbox.insert("1.0", text)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{e}")
    
    def run_pipeline(self):
        # Очищаем холст и выводим текст загрузки
        self.canvas.delete("all")
        self.canvas.create_text(200, 100, text="Идет анализ и генерация...", font=("Arial", 14), fill="gray", anchor="nw")
        self.update()

        try:
            raw_text = self.textbox.get("0.0", "end")
            clean_text = self.prep.process(raw_text)
            doc = self.parser.parse(clean_text)
            self.current_model = self.extractor.extract(doc)
            
            diagram_type = self.combo_type.get()
            if diagram_type == "Диаграмма классов":
                self.current_puml = self.puml_exporter.generate_puml(self.current_model)
            elif diagram_type == "Диаграмма прецедентов":
                self.current_puml = self.puml_exporter.generate_usecase_puml(self.current_model)
            
            self.render_image()

            self.btn_png.configure(state="normal")
            self.btn_svg.configure(state="normal")
            self.btn_xmi.configure(state="normal")

        except Exception as e:
            self.canvas.delete("all")
            self.canvas.create_text(20, 20, text=f"Ошибка: {str(e)}", font=("Arial", 14), fill="red", anchor="nw")

    def render_image(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".puml", mode="w", encoding="utf-8") as tmp:
            tmp.write(self.current_puml)
            tmp_path = tmp.name

        try:
            subprocess.run(['java', '-jar', 'plantuml.jar', '-tpng', tmp_path], check=True)
            self.current_png_path = tmp_path.replace(".puml", ".png")
            
            img = Image.open(self.current_png_path)
            
            # Конвертируем картинку для холста
            self.tk_img = ImageTk.PhotoImage(img)
            
            # Очищаем холст, вставляем картинку и обновляем область прокрутки
            self.canvas.delete("all")
            self.canvas.create_image(10, 10, anchor="nw", image=self.tk_img)
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def export_png(self):
        if not self.current_png_path or not os.path.exists(self.current_png_path):
            return
        save_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png")], title="Сохранить диаграмму")
        if save_path:
            shutil.copy(self.current_png_path, save_path)
            messagebox.showinfo("Успех", f"Диаграмма сохранена в:\n{save_path}")

    def export_svg(self):
        if not self.current_puml:
            return
        save_path = filedialog.asksaveasfilename(defaultextension=".svg", filetypes=[("SVG Vector Image", "*.svg")], title="Сохранить векторную диаграмму")
        if save_path:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".puml", mode="w", encoding="utf-8") as tmp:
                tmp.write(self.current_puml)
                tmp_path = tmp.name
            
            svg_tmp_path = tmp_path.replace(".puml", ".svg")
            try:
                subprocess.run(['java', '-jar', 'plantuml.jar', '-tsvg', tmp_path], check=True)
                shutil.copy(svg_tmp_path, save_path)
                messagebox.showinfo("Успех", f"Векторная диаграмма сохранена в:\n{save_path}")
            finally:
                if os.path.exists(tmp_path): os.remove(tmp_path)
                if os.path.exists(svg_tmp_path): os.remove(svg_tmp_path)

    def export_xmi(self):
        if not self.current_model:
            return
        save_path = filedialog.asksaveasfilename(defaultextension=".xmi", filetypes=[("XMI Model File", "*.xmi"), ("XML File", "*.xml")], title="Экспорт модели XMI")
        if save_path:
            xmi_content = self.xmi_exporter.generate_xmi(self.current_model)
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(xmi_content)
            messagebox.showinfo("Успех", f"XML/XMI модель успешно сгенерирована и сохранена в:\n{save_path}")

if __name__ == "__main__":
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")
    app = App()
    app.mainloop()