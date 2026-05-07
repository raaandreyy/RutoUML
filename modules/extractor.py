from spacy.tokens import Doc
# Импортируем нашу структуру данных из первого файла
from core.models import UMLModel, UMLClass, UMLAttribute, UMLMethod

class Extractor:
    """
    Модуль 3 и 4: Извлечение UML-сущностей и построение IR-модели
    Реализует теоретико-множественную фильтрацию (изоморфизм подграфов)
    """
    def extract(self, doc: Doc) -> UMLModel:
        # Создаем пустую модель данных
        model = UMLModel(name="SystemModel")

        # --- ПРОХОД 1: Извлечение Классов и Методов ---
        for token in doc:
            # ПРАВИЛО 1 (из ТЗ): Классы - это существительные (NOUN) в роли подлежащего (nsubj) или корня (ROOT)
            if token.pos_ == "NOUN" and token.dep_ in ("nsubj", "nsubj:pass", "ROOT"):
                # Лемму пишем с большой буквы (Система, Пользователь)
                class_name = token.lemma_.capitalize()
                uml_class = model.get_or_create_class(class_name)

                # ПРАВИЛО 3 (из ТЗ): Методы идентифицируются через глаголы-родители
                head = token.head
                if head.pos_ == "VERB":
                    # Собираем главный глагол и ВСЕ его однородные сказуемые (conjuncts)
                    action_verbs = [head]
                    for conj in head.conjuncts:
                        if conj.pos_ == "VERB":
                            action_verbs.append(conj)
                    
                    # Теперь для каждого найденного действия создаем свой метод
                    for verb in action_verbs:
                        method_name = verb.lemma_
                        
                        # Ищем аргументы (дополнения) ИМЕННО для этого конкретного глагола
                        args = []
                        for child in verb.children:
                            if child.dep_ in ("obj", "dobj"):
                                args.append(child.lemma_)
                        
                        # Склеиваем метод и аргументы
                        args_str = ", ".join(args)
                        full_method_name = f"{method_name}({args_str})" if args else f"{method_name}()"
                        
                        # Добавляем метод в наш класс
                        uml_class.add_method(UMLMethod(name=full_method_name))

        # --- ПРОХОД 2: Извлечение Атрибутов ---
        # Делаем вторым проходом, чтобы все классы уже были созданы
        for token in doc:
            if token.pos_ == "NOUN":
                class_name = token.lemma_.capitalize()
                
                # Проверяем: если это существительное признано Классом, ищем для него атрибуты
                if class_name in model.classes:
                    uml_class = model.classes[class_name]
                    
                    for child in token.children:
                        # ПРАВИЛО 2.1: Согласованные прилагательные (amod)
                        if child.dep_ == "amod":
                            uml_class.add_attribute(UMLAttribute(name=child.lemma_))
                        
                        # ПРАВИЛО 2.2: Существительные в родительном падеже (Case=Gen)
                        elif child.dep_ == "nmod" and child.morph.get("Case") == ["Gen"]:
                            uml_class.add_attribute(UMLAttribute(name=child.lemma_))

        return model

# --- Блок для ручного тестирования конвейера ---
if __name__ == "__main__":
    # Импортируем парсер из предыдущего шага
    from modules.nlp_parser import NLPParser
    
    print("Инициализация конвейера...")
    parser = NLPParser()
    extractor = Extractor()
    
    text = "Система генерирует отчет. Зарегистрированный пользователь нажимает первую кнопку."
    print(f"\nАнализируем текст: {text}\n")
    
    # 1. NLP Анализ
    doc = parser.parse(text)
    
    # 2. Экстракция UML
    uml_model = extractor.extract(doc)
    
    # 3. Красивый вывод результата
    print("=== РЕЗУЛЬТАТ: СГЕНЕРИРОВАННАЯ UML-МОДЕЛЬ ===")
    for cls_name, cls_obj in uml_model.classes.items():
        print(f"Класс: {cls_name}")
        
        if cls_obj.attributes:
            print("  Атрибуты:")
            for attr in cls_obj.attributes:
                print(f"    - {attr.name}")
        
        if cls_obj.methods:
            print("  Методы:")
            for method in cls_obj.methods:
                print(f"    + {method.name}")
        print("-" * 40)