import unittest

from kaw.services.poll.managers.world_chat import WorldChatManager


class TestChatManager(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.manager = WorldChatManager(5)  # type: ignore

    def test_parse_main_bar(self):
        cases = {
            "NOTH 44": 44,
            "noth 44": 44,
            "noth 44 6bc": 44,
            "noth 44%": 44,
            "noth 6b": None,
            "N6": 6,
            "G23": 23,
            "GOTH16": 16,
            "noth99": 99,
            "G 19%": 19,
            "N60%": 60,
        }

        for case, answer in cases.items():
            assert self.manager.parse_main_bar(case) == answer
