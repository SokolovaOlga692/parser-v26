#!/usr/bin/env python3
"""
Интерфейс командной строки для парсера (вариант 26)
"""

import sys
import argparse
from pathlib import Path
from parser import ConfigParser26


def main():
    parser = argparse.ArgumentParser(
        description='Парсер учебного конфигурационного языка (вариант 26)',
        epilog='Пример: python cli.py config.conf'
    )

    parser.add_argument(
        'input_file',
        type=str,
        help='Путь к входному файлу с конфигурацией'
    )

    args = parser.parse_args()

    # Проверяем существование файла
    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"Ошибка: файл '{args.input_file}' не найден", file=sys.stderr)
        sys.exit(1)

    try:
        # Читаем файл
        with open(input_path, 'r', encoding='utf-8') as f:
            config_text = f.read()

        # Парсим
        config_parser = ConfigParser26()
        xml_output = config_parser.parse(config_text)

        # Выводим в stdout
        print(xml_output)

    except Exception as e:
        print(f"Ошибка при обработке файла: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()