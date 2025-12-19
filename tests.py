#!/usr/bin/env python3
"""
Тесты для парсера (вариант 26)
"""

import unittest
from parser import ConfigParser26


class TestConfigParser26(unittest.TestCase):
    def setUp(self):
        self.parser = ConfigParser26()

    def test_remove_comments(self):
        text = "key = value NB. это комментарий\nanother = 'text'"
        result = self.parser.remove_comments(text)
        self.assertEqual(result, "key = value \nanother = 'text'")

    def test_parse_number(self):
        # Десятичные
        self.assertEqual(self.parser.parse_number("123"), 123)
        # Восьмеричные
        self.assertEqual(self.parser.parse_number("o10"), 8)
        self.assertEqual(self.parser.parse_number("o77"), 63)
        # Двоичные
        self.assertEqual(self.parser.parse_number("ob1010"), 10)
        self.assertEqual(self.parser.parse_number("ob1111"), 15)
        # Шестнадцатеричные
        self.assertEqual(self.parser.parse_number("oiA"), 10)
        self.assertEqual(self.parser.parse_number("oiFF"), 255)

    def test_parse_string(self):
        self.assertEqual(self.parser.parse_string("'text'"), "text")
        self.assertEqual(self.parser.parse_string("'Hello World'"), "Hello World")

    def test_parse_array(self):
        config = "data = #( 'red' 'green' 'blue' o1 o2 o3 );"
        xml = self.parser.parse(config)
        self.assertIn("data", xml)
        self.assertIn("red", xml)
        self.assertIn("blue", xml)

    def test_parse_dict(self):
        config = """
        user = @{
            name = 'Иван';
            age = o22;
            active = true;
        };
        """
        xml = self.parser.parse(config)
        self.assertIn("user", xml)
        self.assertIn("Иван", xml)
        self.assertIn("age", xml)

    def test_parse_constants(self):
        config = """
        let max_users = o100;
        let app_name = 'TestApp';

        config = @{
            name = .app_name.;
            users = .max_users.;
        };
        """
        xml = self.parser.parse(config)
        self.assertIn("TestApp", xml)
        self.assertIn("users", xml)

    def test_parse_nested(self):
        config = """
        settings = @{
            colors = #( 'red' 'green' );
            user = @{
                name = 'Анна';
                id = ob1101;
            };
        };
        """
        xml = self.parser.parse(config)
        self.assertIn("settings", xml)
        self.assertIn("colors", xml)
        self.assertIn("user", xml)
        self.assertIn("Анна", xml)

    def test_parse_complex(self):
        config = """
        NB. Сложный пример
        let default_port = o3777;

        server = @{
            name = 'MainServer';
            port = .default_port.;
            ips = #( '192.168.o1.o10' '192.168.o1.o20' );
            settings = @{
                ssl = true;
                timeout = o100;
            };
        };
        """

        xml = self.parser.parse(config)
        self.assertIn("server", xml)
        self.assertIn("MainServer", xml)
        self.assertIn("port", xml)
        self.assertIn("ips", xml)
        self.assertIn("settings", xml)

    def test_parse_multiple_root(self):
        config = """
        let version = 1;

        app = 'MyApp';
        count = o12;
        items = #( 'a' 'b' 'c' );
        """

        xml = self.parser.parse(config)
        self.assertIn("app", xml)
        self.assertIn("count", xml)
        self.assertIn("items", xml)

    def test_parse_error_handling(self):
        config = "data = @{ name = ; };"
        with self.assertRaises(ValueError):
            self.parser.parse(config)


def run_tests():
    """Запуск всех тестов"""
    suite = unittest.TestLoader().loadTestsFromTestCase(TestConfigParser26)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    run_tests()