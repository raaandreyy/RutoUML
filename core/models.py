import uuid
from enum import Enum
from typing import List, Dict, Optional

class RelationType(Enum):
    ASSOCIATION = "ASSOCIATION"
    INHERITANCE = "INHERITANCE"
    AGGREGATION = "AGGREGATION"
    COMPOSITION = "COMPOSITION"
    DEPENDENCY = "DEPENDENCY"

class Visibility(Enum):
    PUBLIC = "+"
    PRIVATE = "-"
    PROTECTED = "#"
    PACKAGE = "~"

class UMLParameter:
    def __init__(self, name: str, data_type: str = "string"):
        self.name = name
        self.data_type = data_type

class UMLAttribute:
    def __init__(self, name: str, data_type: str = "string", visibility: Visibility = Visibility.PRIVATE):
        self.name = name
        self.data_type = data_type
        self.visibility = visibility
        self.uuid = str(uuid.uuid4())

class UMLMethod:
    def __init__(self, name: str, return_type: str = "void", visibility: Visibility = Visibility.PUBLIC):
        self.name = name
        self.return_type = return_type
        self.visibility = visibility
        self.parameters: List[UMLParameter] = []
        self.uuid = str(uuid.uuid4())

class UMLClass:
    def __init__(self, name: str):
        self.name = name
        self.uuid = str(uuid.uuid4())
        self.attributes: List[UMLAttribute] = []
        self.methods: List[UMLMethod] = []
        self.is_abstract: bool = False

    def add_attribute(self, attribute: UMLAttribute):
        # Дедупликация (добавляем, только если атрибута с таким именем еще нет)
        if not any(attr.name == attribute.name for attr in self.attributes):
            self.attributes.append(attribute)

    def add_method(self, method: UMLMethod):
        # Проверка на уникальность по имени метода
        if not any(m.name == method.name for m in self.methods):
            self.methods.append(method)

class UMLRelationship:
    def __init__(self, source: UMLClass, target: UMLClass, rel_type: RelationType):
        self.source = source
        self.target = target
        self.rel_type = rel_type
        self.uuid = str(uuid.uuid4())
        self.source_multiplicity: str = ""
        self.target_multiplicity: str = ""

class UMLModel:
    def __init__(self, name: str = "GeneratedModel"):
        self.name = name
        # Словарь классов: ключ - имя класса (лемма), значение - объект UMLClass
        self.classes: Dict[str, UMLClass] = {}
        # Список связей
        self.relationships: List[UMLRelationship] = []

    def get_or_create_class(self, class_name: str) -> UMLClass:
        # Реализует паттерн реестра для дедупликации классов
        if class_name not in self.classes:
            self.classes[class_name] = UMLClass(class_name)
        return self.classes[class_name]