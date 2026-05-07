from core.models import UMLModel

class PlantUMLExporter:
    """
    Модуль 5: Визуализация и экспорт.
    Отвечает за генерацию синтаксиса PlantUML на основе IR-модели.
    """
    def generate_puml(self, model: UMLModel) -> str:
        """
        Генерирует строку в формате PlantUML из нашей UML-модели.
        """
        lines = []
        
        # Заголовок PlantUML
        lines.append("@startuml")
        lines.append(f"title {model.name}")
        lines.append("skinparam classAttributeIconSize 0") # Чтобы рисовались +, -, а не иконки
        lines.append("")

        # 1. Генерация классов, их атрибутов и методов
        for class_name, cls_obj in model.classes.items():
            lines.append(f"class {class_name} {{")
            
            # Добавляем атрибуты
            for attr in cls_obj.attributes:
                # attr.visibility.value - это значок '+' или '-' из Enum
                lines.append(f"  {attr.visibility.value} {attr.name}: {attr.data_type}")
                
            # Разделитель между атрибутами и методами (если есть и то, и другое)
            if cls_obj.attributes and cls_obj.methods:
                lines.append("  ==")
                
            # Добавляем методы
            for method in cls_obj.methods:
                lines.append(f"  {method.visibility.value} {method.name}: {method.return_type}")
                
            lines.append("}")
            lines.append("")

        # 2. Генерация связей (отношений)
        # Пока мы извлекали только классы и методы, но закладываем логику на будущее
        for rel in model.relationships:
            source = rel.source.name
            target = rel.target.name
            
            if rel.rel_type.name == "INHERITANCE":
                lines.append(f"{target} <|-- {source}")
            elif rel.rel_type.name == "AGGREGATION":
                lines.append(f"{source} o-- {target}")
            elif rel.rel_type.name == "COMPOSITION":
                lines.append(f"{source} *-- {target}")
            else:
                lines.append(f"{source} --> {target}")

        # Подвал PlantUML
        lines.append("@enduml")
        
        # Склеиваем все строки с переносом строки
        return "\n".join(lines)


# --- Блок для ручного тестирования конвейера (От текста до кода диаграммы) ---
if __name__ == "__main__":
    from modules.nlp_parser import NLPParser
    from modules.extractor import Extractor
    
    print("Инициализация полного конвейера...\n")
    parser = NLPParser()
    extractor = Extractor()
    exporter = PlantUMLExporter()
    
    text = "Система генерирует отчет. Зарегистрированный пользователь нажимает первую кнопку."
    
    # Конвейер в действии:
    doc = parser.parse(text)                  # Текст -> NLP
    uml_model = extractor.extract(doc)        # NLP -> IR Модель
    puml_code = exporter.generate_puml(uml_model) # IR Модель -> PlantUML
    
    print("=== СГЕНЕРИРОВАННЫЙ КОД PLANTUML ===")
    print(puml_code)