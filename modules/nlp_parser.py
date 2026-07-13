import spacy
from spacy.tokens import Doc

class NLPParser:
    # Модуль 2: лингвистический анализ
    # Загружает модель spaCy и выполняет морфологический и синтаксический разбор текста
    def __init__(self):
        print("Загрузка языковой модели ru_core_news_lg... (это может занять пару секунд)")
        try:
            self.nlp = spacy.load("ru_core_news_lg")
            print("Модель успешно загружена!")
        except OSError:
            raise OSError(
                "Модель 'ru_core_news_lg' не найдена. \n"
                "Пожалуйста, скачайте её командой: python -m spacy download ru_core_news_lg"
            )

    def parse(self, text: str) -> Doc:
        # Преобразует строку текста в аннотированный объект Doc.
        # Внутри объекта уже выполнены токенизация, лемматизация, POS-теггинг и построение дерева.
        if not text.strip():
            # Если передали пустую строку, возвращаем пустой документ
            return self.nlp.make_doc("")
            
        # Запуск нейросетевого конвейера обработки
        return self.nlp(text)

