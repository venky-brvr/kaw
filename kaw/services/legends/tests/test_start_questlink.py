# python3 -m unittest kaw.services.legends.tests.test_start_questlink.TestStartQuestlink

import unittest
from unittest.mock import MagicMock, patch

from kaw.models.collect_user_quest_model import UserQuest
from kaw.models.get_active_user_quests import (
    GetActiveUserQuestsModel,
)
from kaw.services.base import Service
from kaw.services.legends.factory import LegendTasks
from kaw.services.legends.models import Questlines
from kaw.services.legends.service import LegendService
from kaw.services.legends.tests.datas import MOCK_USER_DATA
from kaw.user import User


class MockUser:
    def __init__(self):
        self.data = MOCK_USER_DATA

    def get_active_user_quests(self, *args, **kwargs):
        return None


class MockService(Service):
    def run(self, user: User):
        pass


class TestStartQuestlink(unittest.TestCase):
    @classmethod
    def setUp(self):
        super().setUp(self)
        self.user = MockUser()
        self.user.email = "Mock@gmail.com"
        self.user.username = "MockUser"
        self.service = LegendService()

    @patch("kaw.services.legends.managers.Manager.start_questline")
    def test_requirements_not_met(self, mock: MagicMock):
        # Test that the questlink questline gets initiated once its requirements are met.
        active_quests = GetActiveUserQuestsModel(root={}).root
        questlines = Questlines(**self.user.data.questlines)
        manager = self.service.initialize_manager(
            task=LegendTasks.START_QUESTLINK,
            user=self.user,
            questlines=questlines.root,
            active_quests=active_quests,
        )
        self.user.data.event_items = 0
        questline = questlines.get_questline(4575)
        res = questline.is_requirements_met(self.user.data)
        self.assertEqual(False, res)
        # Now test that the requirements are met.
        self.user.data.event_items = 2000
        res = questline.is_requirements_met(self.user.data)
        self.assertEqual(True, res)

    @patch("kaw.services.legends.managers.Manager.start_questline")
    def test_start_unitiated_questlink_questline(self, mock: MagicMock):
        # Test that the questlink questline gets initiated once its requirements are met.
        active_quests = GetActiveUserQuestsModel(root={}).root
        questlines = Questlines(**self.user.data.questlines)
        manager = self.service.initialize_manager(
            task=LegendTasks.START_QUESTLINK,
            user=self.user,
            questlines=questlines.root,
            active_quests=active_quests,
        )
        self.user.data.event_items = 2000
        manager.go()
        mock.assert_called()
        mock.assert_called_once_with(4575)

    @patch("kaw.services.legends.managers.Manager.select_questlink")
    @patch("kaw.services.legends.managers.Manager.start_questline")
    def test_make_first_questlink_selection(
        self,
        mock_questline: MagicMock,
        mock_questlink: MagicMock,
    ):
        # Test that the first questlink selection is made after the questline is initiated.
        # After the questline is started, the HARD questlink should be initiated by default.
        active_quests = GetActiveUserQuestsModel(
            root={
                "123": UserQuest(
                    id=123,
                    user_id=111,
                    quest_id=18799,
                    questline_id=4575,
                    start_date=1,
                    end_date=99999999999,
                    collect_by_date=99999999999,
                    collect_date=None,
                    expire_date=99999999999,
                    task_end_date=99999999999,
                    completed=False,
                    iteration=1,
                    selected_questlink_id=None,
                    user_quest_tasks={},
                ),
            },
        ).root
        questlines = Questlines(**self.user.data.questlines)
        manager = self.service.initialize_manager(
            task=LegendTasks.START_QUESTLINK,
            user=self.user,
            questlines=questlines.root,
            active_quests=active_quests,
        )
        self.user.data.event_items = 2000
        manager.go()
        mock_questlink.assert_called()
        mock_questlink.assert_called_once_with(1812, 123)

    @patch("kaw.services.legends.managers.Manager.select_questlink")
    @patch("kaw.services.legends.managers.Manager.start_questline")
    def test_make_first_questlink_selection_different_difficulty(
        self,
        mock_questline: MagicMock,
        mock_questlink: MagicMock,
    ):
        # Same as the previous example, but with a difficulty explicitly provided.
        # In this case, EASY difficulty.
        #
        active_quests = GetActiveUserQuestsModel(
            root={
                "123": UserQuest(
                    id=123,
                    user_id=111,
                    quest_id=18799,
                    questline_id=4575,
                    start_date=1,
                    end_date=99999999999,
                    collect_by_date=99999999999,
                    collect_date=None,
                    expire_date=99999999999,
                    task_end_date=99999999999,
                    completed=False,
                    iteration=1,
                    selected_questlink_id=None,
                    user_quest_tasks={},
                ),
            },
        ).root
        questlines = Questlines(**self.user.data.questlines)
        manager = self.service.initialize_manager(
            task=LegendTasks.START_QUESTLINK,
            user=self.user,
            questlines=questlines.root,
            active_quests=active_quests,
        )
        self.user.data.event_items = 2000
        manager.go()
        mock_questlink.assert_called()
        mock_questlink.assert_called_once_with(1812, 123)

    @patch("kaw.services.legends.managers.Manager.select_questlink")
    @patch("kaw.services.legends.managers.Manager.start_questline")
    def test_make_next_questlink_selection(
        self,
        mock_questline: MagicMock,
        mock_questlink: MagicMock,
    ):
        # After the first questlink selection is collected, test that the
        # next questlink difficulty is selected.
        active_quests = GetActiveUserQuestsModel(
            root={
                123: UserQuest(
                    id=123,
                    user_id=111,
                    quest_id=18799,
                    questline_id=4575,
                    start_date=1,
                    end_date=99999999999,
                    collect_by_date=99999999999,
                    collect_date=8888888888,
                    expire_date=99999999999,
                    task_end_date=99999999999,
                    completed=True,
                    iteration=1,
                    selected_questlink_id=1812,
                    user_quest_tasks={},
                ),
                # This entry is for the first quest in the HARD questlink.
                124: UserQuest(
                    id=124,
                    user_id=111,
                    quest_id=18806,
                    questline_id=4575,
                    start_date=1,
                    end_date=99999999999,
                    collect_by_date=99999999999,
                    collect_date=888888888888,
                    expire_date=99999999999,
                    task_end_date=99999999999,
                    completed=True,
                    iteration=1,
                    selected_questlink_id=None,
                    user_quest_tasks={},
                ),
                125: UserQuest(
                    id=125,
                    user_id=111,
                    quest_id=18799,
                    questline_id=4575,
                    start_date=1,
                    end_date=99999999999,
                    collect_by_date=99999999999,
                    collect_date=None,
                    expire_date=99999999999,
                    task_end_date=99999999999,
                    completed=False,
                    iteration=1,
                    selected_questlink_id=None,
                    user_quest_tasks={},
                ),
            },
        ).root
        questlines = Questlines(**self.user.data.questlines)
        manager = self.service.initialize_manager(
            task=LegendTasks.START_QUESTLINK,
            user=self.user,
            questlines=questlines.root,
            active_quests=active_quests,
        )
        self.user.data.event_items = 2000
        manager.go()
        mock_questlink.assert_called()
        mock_questlink.assert_called_once_with(1811, 125)

    def test_make_final_questlink_selection(self):
        # After the penultimate questlink is collected, test that the
        # final remaining questlink is selected.
        ...

    def test_no_questlink_initiated_when_all_completed(self):
        # Test that no questlink is attempted to be reinitiated when all
        # questlink options are completed.
        ...
