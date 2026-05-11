from core.models import UMLModel
from lxml import etree

class PlantUMLExporter:
    """
    Модуль 5: Визуализация и экспорт
    Отвечает за генерацию синтаксиса PlantUML на основе IR-модели
    """
    def generate_puml(self, model: UMLModel) -> str:
        """
        Генерирует строку в формате PlantUML из UML-модели
        """
        lines = []
        
        # Заголовок PlantUML
        lines.append("@startuml")
        lines.append(f"title {model.name}")
        lines.append("skinparam classAttributeIconSize 0") # Чтобы рисовались +, -, а не иконки
        lines.append("")

        # 1. Генерация классов, их атрибутов и методов
        for class_name, cls_obj in model.classes.items():
            # Проверяем флаг абстрактности и меняем сигнатуру
            if cls_obj.is_abstract:
                lines.append(f"abstract class {class_name} {{")
            else:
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
        for rel in model.relationships:
            source = rel.source.name
            target = rel.target.name
            sm = rel.source_multiplicity
            tm = rel.target_multiplicity
            
            if rel.rel_type.name == "INHERITANCE":
                # В наследовании кардинальность по стандарту UML не указывается
                lines.append(f"{target} <|-- {source}")
            elif rel.rel_type.name == "AGGREGATION":
                lines.append(f'{source} "{sm}" o-- "{tm}" {target}')
            elif rel.rel_type.name == "COMPOSITION":
                lines.append(f'{source} "{sm}" *-- "{tm}" {target}')
            else:
                lines.append(f'{source} "{sm}" --> "{tm}" {target}')

        # Подвал PlantUML
        lines.append("@enduml")
        
        # Склеиваем все строки с переносом строки
        return "\n".join(lines)
    

    def generate_usecase_puml(self, model: UMLModel) -> str:
        """
        Генерирует Диаграмму Прецедентов (Use Case) на основе той же IR-модели.
        Классы становятся Акторами, а Методы - Прецедентами.
        """
        lines = []
        lines.append("@startuml")
        lines.append("left to right direction") # Стандартное направление слева направо для Use Case
        lines.append(f"title {model.name} - Use Case Diagram")
        lines.append('skinparam actorStyle awesome') # Делает человечков более современными
        lines.append("")

        # 1. Генерируем Акторов (Извлекаем из классов)
        for class_name, cls_obj in model.classes.items():
            # Делаем уникальный ID из UUID, убирая дефисы
            actor_id = f"actor_{cls_obj.uuid.replace('-', '')}"
            lines.append(f'actor "{class_name}" as {actor_id}')
            
        lines.append("")

        # 2. Генерируем Прецеденты и связи
        uc_counter = 1
        for class_name, cls_obj in model.classes.items():
            actor_id = f"actor_{cls_obj.uuid.replace('-', '')}"
            
            for method in cls_obj.methods:
                uc_id = f"UC_{uc_counter}"
                # Превращаем "нажимать(кнопка)" обратно в читаемую фразу "нажимать кнопка"
                uc_name = method.name.replace('(', ' ').replace(')', '').strip()
                
                lines.append(f'usecase "{uc_name}" as {uc_id}')
                # Связываем актора с прецедентом
                lines.append(f"{actor_id} --> {uc_id}")
                uc_counter += 1

        lines.append("@enduml")
        return "\n".join(lines)


class XMIExporter:
    """
    Генератор формата XMI (XML Metadata Interchange) на основе IR-модели.
    Совместим со стандартом UML 2.x.
    """
    def generate_xmi(self, model) -> str:
        # Пространства имен для стандарта XMI и UML
        xmi_ns = "http://schema.omg.org/spec/XMI/2.1"
        uml_ns = "http://schema.omg.org/spec/UML/2.1"
        nsmap = {'xmi': xmi_ns, 'uml': uml_ns}
        
        # Корневой элемент <xmi:XMI>
        root = etree.Element(f"{{{xmi_ns}}}XMI", nsmap=nsmap)
        root.set(f"{{{xmi_ns}}}version", "2.1")

        # Основная модель <uml:Model>
        model_node = etree.SubElement(root, f"{{{uml_ns}}}Model", name=model.name)

        # Генерация классов, атрибутов и методов
        for cls_name, cls_obj in model.classes.items():
            class_node = etree.SubElement(model_node, "packagedElement")
            class_node.set(f"{{{xmi_ns}}}type", "uml:Class")
            # Используем сгенерированный UUID для связности графа
            class_node.set(f"{{{xmi_ns}}}id", cls_obj.uuid)
            class_node.set("name", cls_name)

            if cls_obj.is_abstract:
                class_node.set("isAbstract", "true")

            for attr in cls_obj.attributes:
                attr_node = etree.SubElement(class_node, "ownedAttribute")
                attr_node.set(f"{{{xmi_ns}}}id", attr.uuid)
                attr_node.set("name", attr.name)

            for method in cls_obj.methods:
                op_node = etree.SubElement(class_node, "ownedOperation")
                op_node.set(f"{{{xmi_ns}}}id", method.uuid)
                op_node.set("name", method.name)
                
        # Сериализация XML-дерева в строку
        return etree.tostring(root, pretty_print=True, xml_declaration=True, encoding="UTF-8").decode("utf-8")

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