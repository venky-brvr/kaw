# python3 -m unittest services.legends.tests.test_start_controller.TestStartLegendController

import unittest

from service import LegendService

from kaw.services.legends.tests.datas import MOCK_USER_DATA


class MockUser:
    def __init__(self):
        self.data = MOCK_USER_DATA

    def start_questline(self, *args, **kwargs):
        return None

    def make_questlink_selection(self, *args, **kwargs):
        return None


class TestStartLegendController(unittest.TestCase):
    @classmethod
    def setUp(self):
        super().setUp(self)
        self.user = MockUser()
        self.user.email = "Mock@gmail.com"
        self.user.username = "MockUser"
        self.service = LegendService()
