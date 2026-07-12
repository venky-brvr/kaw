# ruff: noqa
from pydantic import BaseModel, RootModel
from typing import Dict, Optional

from .utils import Empty
from .collect_user_quest_model import UserQuest


class GetActiveUserQuestsModel(RootModel[Dict[str, UserQuest]]):
    root: Dict[int, UserQuest]
