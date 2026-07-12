# ruff: noqa
from pydantic import RootModel, Field
from typing import Dict


class GetUserQuestTaskStatesModel(RootModel[dict[str, int]]):
    root: Dict[str, int]
