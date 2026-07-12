import unittest
from os.path import dirname, join

from kaw import AccountConfigJSON


class TestConfig(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config_file = join(dirname(__file__), "example.account.json")

    def test_main_model(self):
        c = AccountConfigJSON(self.config_file)

    def test_init_calls_validate(self):
        pass

    def test_validate(self):
        pass

    def test_empty_config_fails(self):
        pass

    def test_config_is_validated(self):
        pass

    def test_invalid_config_raises(self):
        pass
