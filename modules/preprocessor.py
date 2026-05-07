import os
import re
from docx import Document

class Preprocessor:
    # Модуль 1: ввод и предобработка данных
    # Отвечает за чтение файлов (.txt, .docx) и нормализацию текста
    
    def read_file(self, filepath: str) -> str:
        # Извлекает текст из файла поддерживаемого формата
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Файл не найден: {filepath}")

        ext = os.path.splitext(filepath)[1].lower()
        
        if ext == '.txt':
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
                
        elif ext == '.docx':
            doc = Document(filepath)
            # Собираем текст из всех абзацев, игнорируя пустые
            return '\n'.join([p.text for p in doc.paragraphs if p.text.strip()])
            
        else:
            raise ValueError(f"Неподдерживаемый формат: {ext}. Ожидается .txt или .docx")

    def normalize_text(self, text: str) -> str:
        # Очищает текст от мусора, мешающего синтаксическому анализу.
        if not text:
            return ""

        # 1. Замена неразрывных пробелов (\xa0) и табуляций на обычный пробел
        text = text.replace('\xa0', ' ').replace('\t', ' ')

        # 2. Унификация кавычек
        text = re.sub(r'[«»“”]', '"', text)

        # 3. Удаление случайных переносов строк внутри предложений.
        # Если после переноса идет строчная буква, склеиваем строку.
        text = re.sub(r'\n\s*([а-яa-z])', r' \1', text)

        # 4. Удаление множественных пробелов
        text = re.sub(r' {2,}', ' ', text)

        # 5. Схлопывание множественных пустых строк в одну
        text = re.sub(r'\n{2,}', '\n', text)

        return text.strip()

    def process(self, input_data: str, is_file: bool = False) -> str:
        """
        Точка входа в модуль.
        :param input_data: Текст или путь к файлу
        :param is_file: Флаг, указывает, является ли input_data путем к файлу
        :return: Нормализованная строка
        """
        if is_file:
            raw_text = self.read_file(input_data)
        else:
            raw_text = input_data
            
        return self.normalize_text(raw_text)

# Блок для ручного тестирования модуля
if __name__ == "__main__":
    prep = Preprocessor()
    # Эмулируем грязный ввод с кривыми переносами и двойными пробелами
    test_text = "Система   должна\nгенерировать отчёт.\n\nПользователь нажимает  кнопку."
    print("Было:\n", repr(test_text))
    print("\nСтало:\n", repr(prep.process(test_text)))