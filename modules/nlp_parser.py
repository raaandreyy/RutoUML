import spacy
from spacy.tokens import Doc

class NLPParser:
    # Модуль 2: kингвистический анализ
    # Загружает модель spaCy и выполняет морфологический и синтаксический разбор текста
    def __init__(self):
        print("Загрузка языковой модели ru_core_news_lg... (это может занять пару секунд)")
        try:
            # Загружаем русскую модель. Она инициализируется один раз при старте программы
            self.nlp = spacy.load("ru_core_news_lg")
            print("Модель успешно загружена!")
        except OSError:
            raise OSError(
                "Модель 'ru_core_news_lg' не найдена. \n"
                "Пожалуйста, скачайте её в терминале командой: python -m spacy download ru_core_news_lg"
            )

    def parse(self, text: str) -> Doc:
        # Преобразует строку текста в аннотированный объект Doc.
        # Внутри объекта уже выполнены токенизация, лемматизация, POS-теггинг и построение дерева.
        if not text.strip():
            # Если передали пустую строку, возвращаем пустой документ
            return self.nlp.make_doc("")
            
        # Запуск нейросетевого конвейера обработки
        return self.nlp(text)

# Блок для ручного тестирования модуля
if __name__ == "__main__":
    # 1. Инициализируем парсер
    parser = NLPParser()
    
    # 2. Берем очищенный текст из предыдущего модуля
    test_text = "Система генерирует отчет. Пользователь нажимает первую кнопку."
    
    # 3. Получаем объект Doc
    doc = parser.parse(test_text)
    
    # 4. Выводим результаты в виде красивой таблицы (то самое дерево зависимостей G_dep)
    print(f"\nАнализ текста: '{test_text}'")
    print(f"{'Токен':<15} | {'Лемма':<15} | {'Часть речи (POS)':<17} | {'Связь (Dep)':<12} | {'Родитель (Head)'}")
    print("-" * 80)
    for token in doc:
        # Отсеиваем знаки препинания для наглядности
        if token.pos_ != "PUNCT":
            print(f"{token.text:<15} | {token.lemma_:<15} | {token.pos_:<17} | {token.dep_:<12} | {token.head.text}")