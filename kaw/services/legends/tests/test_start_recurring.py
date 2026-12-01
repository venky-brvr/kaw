# python3 -m unittest kaw.services.legends.tests.test_start_recurring.TestStartRecurring

import unittest
from unittest.mock import MagicMock, patch

from kaw.models.collect_user_quest_model import UserQuest
from kaw.models.get_active_user_quests import (
    GetActiveUserQuestsModel,
)
from kaw.services.base import Service
from kaw.services.legends.factory import LegendTasks
from kaw.services.legends.models import Questline, Questlines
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


class TestStartRecurring(unittest.TestCase):
    @classmethod
    def setUp(self):
        super().setUp(self)
        self.user = MockUser()
        self.user.email = "Mock@gmail.com"
        self.user.username = "MockUser"
        self.service = LegendService()

    @patch("kaw.services.legends.managers.Manager.start_questline")
    def test_start_recurring_start_of_event(self, mock: MagicMock):
        # Test that recurring questlines are started at the start of event.
        active_quests = GetActiveUserQuestsModel(root={}).root
        questlines = Questlines(**self.user.data.questlines)
        manager = self.service.initialize_manager(
            task=LegendTasks.START_RECURRING,
            user=self.user,
            questlines=questlines.root,
            active_quests=active_quests,
        )
        self.user.data.event_items = 0
        manager.go()
        from unittest.mock import call

        expected = [call(4576), call(4577)]
        # We don't make any ordering guarantees.
        mock.assert_has_calls(expected, any_order=True)

    @patch("kaw.services.legends.managers.Manager.start_questline")
    def test_start_recurring_period_two(self, mock: MagicMock):
        # Test that recurring questlines are reinitiated.
        active_quests = GetActiveUserQuestsModel(
            root={
                123: UserQuest(
                    id=123,
                    user_id=111,
                    quest_id=18809,
                    questline_id=4576,
                    start_date=1730919600,
                    end_date=1731092300,
                    collect_by_date=1731092400,
                    collect_date=1731092388,
                    expire_date=1731092400,
                    task_end_date=1731006000,
                    completed=True,
                    iteration=1,
                    selected_questlink_id=1812,
                    user_quest_tasks={},
                ),
                124: UserQuest(
                    id=124,
                    user_id=111,
                    quest_id=18812,
                    questline_id=4577,
                    start_date=1730919600,
                    end_date=1731092300,
                    collect_by_date=1731092400,
                    collect_date=1731092388,
                    expire_date=1731092400,
                    task_end_date=1731006000,
                    completed=True,
                    iteration=1,
                    selected_questlink_id=None,
                    user_quest_tasks={},
                ),
            },
        ).root
        questlines = Questlines(
            root={
                4576: Questline(
                    id=4576,
                    category=55,
                    sort_rank=103,
                    requirements_json=None,
                    period_start_date=1731092400,
                    period_end_date=1731178800,
                    next_period_start_date=1731265200,
                    start_date=1730314800,
                    end_date=1731524400,
                    duration=1440,
                    interval=1440,
                    active=True,
                    has_essential_questlinks=False,
                    version=51832474,
                    quests={
                        "18809": {
                            "id": 18809,
                            "questline_id": 4576,
                            "category": 44,
                            "sort_rank": 1,
                            "asset_id": 51,
                            "duration": None,
                            "min_tasks_completed": 1,
                            "success_quest_id": 18810,
                            "start_costs": [],
                            "collect_costs": [],
                            "rewards": [
                                {
                                    "id": 58849,
                                    "quest_id": 18809,
                                    "category": 1,
                                    "item_type": 1,
                                    "item_id": 5584,
                                    "item_count": 10,
                                },
                            ],
                            "invisible_rewards": [],
                            "unrewards": [],
                            "summary": "Do 15 actions in an Epic Battle",
                            "details": "(Holm arrives at the village under siege, flames rising as Arkosa’s raiders tear through the streets.)",
                            "success_message": "Charge in, soldiers! Save whoever you can and take down any of Arkosa’s forces that stand in your way!",
                            "failure_message": "Maybe tomorrow?",
                            "auto_start": True,
                            "questlinks": [],
                            "tasks": {
                                "21966": {
                                    "id": 21966,
                                    "quest_id": 18809,
                                    "sort_rank": 1,
                                    "optional": False,
                                    "initial_source": 0,
                                    "progress_type": 48,
                                    "progress_id": 0,
                                    "progress_goal": 15,
                                    "progress_parameter_json": None,
                                    "summary": "Do 15 actions on any Epic Battle",
                                    "details": "Join a clan to participate in Epic Battles!",
                                },
                            },
                        },
                    },
                    requirements_met=True,
                ),
                4577: Questline(
                    id=4577,
                    category=44,
                    sort_rank=104,
                    requirements_json=None,
                    period_start_date=1731092400,
                    period_end_date=1731178800,
                    next_period_start_date=1731265200,
                    start_date=1730314800,
                    end_date=1731524400,
                    duration=1440,
                    interval=1440,
                    active=True,
                    has_essential_questlinks=False,
                    version=51832474,
                    quests={
                        "18812": {
                            "id": 18812,
                            "questline_id": 4577,
                            "category": 165,
                            "sort_rank": 1,
                            "asset_id": 9,
                            "duration": None,
                            "min_tasks_completed": 1,
                            "success_quest_id": 18813,
                            "start_costs": [],
                            "collect_costs": [],
                            "rewards": [
                                {
                                    "id": 58854,
                                    "quest_id": 18812,
                                    "category": 1,
                                    "item_type": 1,
                                    "item_id": 5584,
                                    "item_count": 10,
                                },
                            ],
                            "invisible_rewards": [],
                            "unrewards": [],
                            "summary": "Do 5 successful Battle actions",
                            "details": "(Aethel strolls into the market square, where children run about in costumes, reenacting battles between heroes and villains.)",
                            "success_message": "(At first glance, it seems improper, but Aethel quickly realizes the innocence of their play.)",
                            "failure_message": "Maybe tomorrow?",
                            "auto_start": True,
                            "questlinks": [],
                            "tasks": {
                                "21970": {
                                    "id": 21970,
                                    "quest_id": 18812,
                                    "sort_rank": 1,
                                    "optional": False,
                                    "initial_source": 0,
                                    "progress_type": 70,
                                    "progress_id": 0,
                                    "progress_goal": 5,
                                    "progress_parameter_json": None,
                                    "summary": "Do 5 successful actions in Battle",
                                    "details": "Sucessfully perform any action from Battle with another player",
                                },
                            },
                        },
                    },
                    requirements_met=True,
                ),
            },
        )
        now = 1731092420
        questlines = Questlines(**self.user.data.questlines)
        manager = self.service.initialize_manager(
            task=LegendTasks.START_RECURRING,
            user=self.user,
            questlines=questlines.root,
            active_quests=active_quests,
        )
        with patch("kaw.services.legends.models.questline.time") as mock_time:
            mock_time.time.return_value = now
            self.user.data.event_items = 0
            manager.go()
            from unittest.mock import call

            expected = [call(4576), call(4577)]
            # We don't make any ordering guarantees.
            mock.assert_has_calls(expected, any_order=True)
