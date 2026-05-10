from spacy.tokens import Doc
from spacy.matcher import Matcher
from core.models import UMLModel, UMLClass, UMLAttribute, UMLMethod, UMLRelationship, RelationType, Visibility

class Extractor:
    """
    Модуль 3 и 4: Извлечение UML-сущностей и построение IR-модели
    Реализует теоретико-множественную фильтрацию (изоморфизм подграфов)
    """
    def extract(self, doc: Doc) -> UMLModel:
        model = UMLModel(name="SystemModel")

        # Разделяем глаголы-связи и глаголы-владения (для атрибутов)
        RELATION_VERBS = {"являться", "состоять", "использовать"}
        ATTRIBUTE_VERBS = {"иметь", "содержать", "включать"}

        # --- ПРОХОД 1: Извлечение Классов, Методов и Атрибутов ---
        for token in doc:
            if token.pos_ == "NOUN" and token.dep_ in ("nsubj", "nsubj:pass", "ROOT"):
                class_name = token.lemma_.capitalize()
                uml_class = model.get_or_create_class(class_name)

                head = token.head
                if head.pos_ == "VERB":
                    action_verbs = [head]
                    for conj in head.conjuncts:
                        if conj.pos_ == "VERB":
                            action_verbs.append(conj)
                    
                    for verb in action_verbs:
                        method_name = verb.lemma_
                        
                        # Если это структурная связь - пропускаем
                        if method_name in RELATION_VERBS:
                            continue
                            
                        # Если глагол означает владение (иметь) -> это Атрибуты!
                        if method_name in ATTRIBUTE_VERBS:
                            for child in verb.children:
                                if child.dep_ in ("obj", "dobj") and child.pos_ != "PRON":
                                    attr_name = child.lemma_
                                    
                                    # Ищем модификаторы у САМОГО атрибута (пароль -> приватный)
                                    visibility = Visibility.PRIVATE # По умолчанию приватный
                                    data_type = "string"            # По умолчанию строка
                                    
                                    for subchild in child.children:
                                        if subchild.dep_ == "amod":
                                            lemma = subchild.lemma_.lower()
                                            if lemma in ("публичный", "открытый"): visibility = Visibility.PUBLIC
                                            elif lemma in ("защищенный", "защищённый"): visibility = Visibility.PROTECTED
                                            elif lemma in ("приватный", "закрытый", "скрытый"): visibility = Visibility.PRIVATE
                                            elif lemma in ("целочисленный", "числовой"): data_type = "int"
                                            elif lemma in ("строковый", "текстовый"): data_type = "string"
                                            elif lemma in ("логический", "булев"): data_type = "bool"
                                            elif lemma in ("вещественный", "дробный"): data_type = "float"
                                            
                                    uml_class.add_attribute(UMLAttribute(name=attr_name, data_type=data_type, visibility=visibility))
                            continue # Пропускаем, чтобы не делать из этого метод "иметь()"

                        args = []
                        for child in verb.children:
                            if child.dep_ in ("obj", "dobj") and child.pos_ != "PRON":
                                args.append(child.lemma_)
                        
                        args_str = ", ".join(args)
                        full_method_name = f"{method_name}({args_str})" if args else f"{method_name}()"
                        uml_class.add_method(UMLMethod(name=full_method_name))

        # --- ПРОХОД 2: Извлечение свойств самого класса ---
        for token in doc:
            if token.pos_ == "NOUN":
                class_name = token.lemma_.capitalize()
                if class_name in model.classes:
                    uml_class = model.classes[class_name]
                    for child in token.children:
                        if child.dep_ == "amod":
                            # Проверяем маркеры абстракции
                            if child.lemma_.lower() in ("абстрактный", "базовый"):
                                uml_class.is_abstract = True
                            else:
                                # Обычные прилагательные становятся атрибутами
                                uml_class.add_attribute(UMLAttribute(name=child.lemma_, data_type="string", visibility=Visibility.PRIVATE))
                        elif child.dep_ == "nmod" and child.morph.get("Case") == ["Gen"]:
                            # Простые атрибуты через родительный падеж ("имя пользователя")
                            uml_class.add_attribute(UMLAttribute(name=child.lemma_, data_type="string", visibility=Visibility.PRIVATE))

        # --- ПРОХОД 3: Распознавание отношений (Matcher) ---
        matcher = Matcher(doc.vocab)
        matcher.add("INHERITANCE", [[{"POS": "NOUN"}, {"LEMMA": "являться"}, {"POS": "NOUN"}]])
        matcher.add("AGGREGATION", [[{"POS": "NOUN"}, {"LEMMA": "состоять"}, {"LEMMA": "из", "OP": "?"}, {"POS": "NOUN"}]])
        matcher.add("ASSOCIATION", [[{"POS": "NOUN"}, {"LEMMA": "использовать"}, {"POS": "NOUN"}]])

        matches = matcher(doc)
        for match_id, start, end in matches:
            rule_name = doc.vocab.strings[match_id]
            span = doc[start:end]
            
            source_token = span[0]
            target_token = span[-1]

            source_class = model.get_or_create_class(source_token.lemma_.capitalize())
            target_class = model.get_or_create_class(target_token.lemma_.capitalize())
            
            rel_type = RelationType[rule_name]
            rel = UMLRelationship(source_class, target_class, rel_type)

            rel.source_multiplicity = "1"
            if target_token.morph.get("Number") == ["Plur"]:
                rel.target_multiplicity = "*"
            else:
                rel.target_multiplicity = "1"

            model.relationships.append(rel)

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