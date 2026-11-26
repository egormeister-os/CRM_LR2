from dataclasses import dataclass
from decimal import Decimal
@dataclass
class Сотрудник:
    id:int; фио:str; роль:str; логин:str; хешПароля:str
@dataclass
class Клиент:
    id:int; названиеКомпании:str; контактноеЛицо:str; телефон:str; email:str; источник:str
@dataclass
class Сделка:
    id:int; названиеСделки:str; текущийЭтап:str; сумма:Decimal; датаСоздания:str; клиент:int; менеджер:int; описание:str
@dataclass
class Задача:
    id:int; описание:str; срок:str; статус:str; приоритет:str; сделка:int
@dataclass
class Отчет:
    id:int; типОтчета:str; период:str; датаФормирования:str; данные:dict
@dataclass
class ЗаписьИстории:
    id:int; сделка:int; дата:str; сотрудник:int; комментарий:str
