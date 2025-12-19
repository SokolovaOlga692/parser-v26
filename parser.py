#!/usr/bin/env python3
"""
Парсер учебного конфигурационного языка (вариант 26)
"""

import re
from typing import Dict, Any, List, Union
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom


class ConfigParser26:
    def __init__(self):
        self.constants: Dict[str, Any] = {}
        self.result: Dict[str, Any] = {}
        self.current_pos = 0
        self.text = ""

    def remove_comments(self, text: str) -> str:
        """Удаляет комментарии NB. ..."""
        lines = text.split('\n')
        clean_lines = []
        for line in lines:
            nb_index = line.find('NB.')
            if nb_index != -1:
                line = line[:nb_index]
            clean_lines.append(line)
        return '\n'.join(clean_lines)

    def parse_number(self, num_str: str) -> int:
        """Парсит числа в формате o[bs][oi]+"""
        num_str = num_str.strip().lower()

        if num_str.startswith('ob'):
            return int(num_str[2:], 2)
        elif num_str.startswith('oi'):
            return int(num_str[2:], 16)
        elif num_str.startswith('o'):
            return int(num_str[1:], 8)
        else:
            return int(num_str)

    def parse_string(self, text: str) -> str:
        """Парсит строки в кавычках 'текст'"""
        if text.startswith("'") and text.endswith("'"):
            return text[1:-1]
        return text

    def skip_whitespace(self):
        while self.current_pos < len(self.text) and self.text[self.current_pos].isspace():
            self.current_pos += 1

    def parse_value(self) -> Any:
        self.skip_whitespace()

        if self.current_pos >= len(self.text):
            return None

        # Константа .имя.
        if self.text[self.current_pos] == '.':
            end_pos = self.text.find('.', self.current_pos + 1)
            if end_pos == -1:
                raise ValueError(f"Незакрытая константа на позиции {self.current_pos}")

            const_name = self.text[self.current_pos + 1:end_pos].strip()
            self.current_pos = end_pos + 1

            if const_name not in self.constants:
                raise ValueError(f"Неизвестная константа: {const_name}")

            return self.constants[const_name]

        # Массив #(...)
        if self.text[self.current_pos] == '#' and self.current_pos + 1 < len(self.text):
            if self.text[self.current_pos + 1] == '(':
                return self.parse_array()

        # Словарь @{...}
        if self.text[self.current_pos] == '@' and self.current_pos + 1 < len(self.text):
            if self.text[self.current_pos + 1] == '{':
                return self.parse_dict()

        # Строка '...'
        if self.text[self.current_pos] == "'":
            start = self.current_pos
            self.current_pos += 1
            while self.current_pos < len(self.text) and self.text[self.current_pos] != "'":
                self.current_pos += 1

            if self.current_pos >= len(self.text):
                raise ValueError("Незакрытая строка")

            string_value = self.text[start:self.current_pos + 1]
            self.current_pos += 1
            return self.parse_string(string_value)

        # Число
        if self.text[self.current_pos].isdigit() or self.text[self.current_pos] == 'o':
            start = self.current_pos
            while (self.current_pos < len(self.text) and
                   (self.text[self.current_pos].isdigit() or
                    self.text[self.current_pos] in 'obisOBIS')):
                self.current_pos += 1

            num_str = self.text[start:self.current_pos]
            return self.parse_number(num_str)

        # Булево значение
        if self.text.startswith('true', self.current_pos):
            self.current_pos += 4
            return True
        elif self.text.startswith('false', self.current_pos):
            self.current_pos += 5
            return False

        # Имя переменной
        if self.text[self.current_pos].isalpha() or self.text[self.current_pos] == '_':
            start = self.current_pos
            while (self.current_pos < len(self.text) and
                   (self.text[self.current_pos].isalnum() or self.text[self.current_pos] == '_')):
                self.current_pos += 1

            return self.text[start:self.current_pos]

        raise ValueError(f"Неизвестный символ '{self.text[self.current_pos]}' на позиции {self.current_pos}")

    def parse_array(self) -> List[Any]:
        if self.text[self.current_pos:self.current_pos + 2] != '#(':
            raise ValueError("Ожидается начало массива #(")

        self.current_pos += 2
        self.skip_whitespace()

        array = []

        while self.current_pos < len(self.text) and self.text[self.current_pos] != ')':
            if self.text[self.current_pos].isspace():
                self.skip_whitespace()
                continue

            value = self.parse_value()
            if value is not None:
                array.append(value)

            self.skip_whitespace()

        if self.current_pos >= len(self.text) or self.text[self.current_pos] != ')':
            raise ValueError("Незакрытый массив")

        self.current_pos += 1
        return array

    def parse_dict(self) -> Dict[str, Any]:
        if self.text[self.current_pos:self.current_pos + 2] != '@{':
            raise ValueError("Ожидается начало словаря @{")

        self.current_pos += 2
        self.skip_whitespace()

        dictionary = {}

        while self.current_pos < len(self.text) and self.text[self.current_pos] != '}':
            self.skip_whitespace()
            if self.current_pos >= len(self.text):
                break

            # Имя
            if not (self.text[self.current_pos].isalpha() or self.text[self.current_pos] == '_'):
                raise ValueError(f"Ожидается имя, а не '{self.text[self.current_pos]}'")

            start = self.current_pos
            while (self.current_pos < len(self.text) and
                   (self.text[self.current_pos].isalnum() or self.text[self.current_pos] == '_')):
                self.current_pos += 1

            name = self.text[start:self.current_pos]
            self.skip_whitespace()

            # Равенство
            if self.current_pos >= len(self.text) or self.text[self.current_pos] != '=':
                raise ValueError(f"Ожидается = после имени '{name}'")

            self.current_pos += 1
            self.skip_whitespace()

            # Значение
            value = self.parse_value()
            dictionary[name] = value

            self.skip_whitespace()

            # Точка с запятой (опционально)
            if self.current_pos < len(self.text) and self.text[self.current_pos] == ';':
                self.current_pos += 1

            self.skip_whitespace()

        if self.current_pos >= len(self.text) or self.text[self.current_pos] != '}':
            raise ValueError("Незакрытый словарь")

        self.current_pos += 1
        return dictionary

    def parse_let_statement(self) -> bool:
        if not self.text[self.current_pos:].startswith('let '):
            return False

        self.current_pos += 4
        self.skip_whitespace()

        # Имя константы
        start = self.current_pos
        while (self.current_pos < len(self.text) and
               (self.text[self.current_pos].isalnum() or self.text[self.current_pos] == '_')):
            self.current_pos += 1

        const_name = self.text[start:self.current_pos]
        self.skip_whitespace()

        # Равенство
        if self.current_pos >= len(self.text) or self.text[self.current_pos] != '=':
            raise ValueError(f"Ожидается = после имени константы '{const_name}'")

        self.current_pos += 1
        self.skip_whitespace()

        # Значение
        const_value = self.parse_value()
        self.constants[const_name] = const_value

        self.skip_whitespace()

        # Точка с запятой
        if self.current_pos < len(self.text) and self.text[self.current_pos] == ';':
            self.current_pos += 1

        return True

    def parse_assignment(self) -> bool:
        self.skip_whitespace()

        # Проверяем, что это имя
        if self.current_pos >= len(self.text) or not (
                self.text[self.current_pos].isalpha() or self.text[self.current_pos] == '_'):
            return False

        # Имя переменной
        start = self.current_pos
        while (self.current_pos < len(self.text) and
               (self.text[self.current_pos].isalnum() or self.text[self.current_pos] == '_')):
            self.current_pos += 1

        var_name = self.text[start:self.current_pos]
        self.skip_whitespace()

        # Равенство
        if self.current_pos >= len(self.text) or self.text[self.current_pos] != '=':
            return False

        self.current_pos += 1
        self.skip_whitespace()

        # Значение
        var_value = self.parse_value()
        self.result[var_name] = var_value

        self.skip_whitespace()

        # Точка с запятой
        if self.current_pos < len(self.text) and self.text[self.current_pos] == ';':
            self.current_pos += 1

        return True

    def dict_to_xml(self, data: Dict[str, Any], root_name: str = "config") -> str:
        """Преобразует словарь в XML"""

        def dict_to_element(tag: str, value: Any) -> Element:
            elem = Element(tag)

            if isinstance(value, dict):
                for k, v in value.items():
                    elem.append(dict_to_element(k, v))
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    child = dict_to_element("item", item)
                    child.set("index", str(i))
                    elem.append(child)
            else:
                if isinstance(value, bool):
                    elem.text = "true" if value else "false"
                else:
                    elem.text = str(value)

            return elem

        root = dict_to_element(root_name, data)

        # Красивое форматирование
        rough_string = tostring(root, 'utf-8')
        reparsed = minidom.parseString(rough_string)
        return reparsed.toprettyxml(indent="  ")

    def parse(self, config_text: str) -> str:
        """Основная функция парсинга"""
        self.constants.clear()
        self.result.clear()
        self.current_pos = 0

        # Удаляем комментарии
        self.text = self.remove_comments(config_text)

        # Парсим весь текст
        while self.current_pos < len(self.text):
            self.skip_whitespace()
            if self.current_pos >= len(self.text):
                break

            # Пробуем распарсить let
            if self.parse_let_statement():
                continue

            # Пробуем распарсить присваивание
            if self.parse_assignment():
                continue

            # Пробуем распарсить словарь в корне
            if self.text[self.current_pos] == '@' and self.current_pos + 1 < len(self.text):
                if self.text[self.current_pos + 1] == '{':
                    dict_value = self.parse_dict()
                    self.result.update(dict_value)
                    continue

            # Пробуем распарсить массив в корне
            if self.text[self.current_pos] == '#':
                array_value = self.parse_array()
                self.result["array"] = array_value
                continue

            # Неизвестный символ - пропускаем
            self.current_pos += 1

        # Преобразуем в XML
        return self.dict_to_xml(self.result)