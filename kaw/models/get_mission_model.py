# ruff: noqa
from typing import Optional

from pydantic import BaseModel


class GetMissionModel(BaseModel):
    id: int
    series: int
    title: str
    brief_description: str
    description: str
    duration: int
    enabled: bool
    best_time: Optional[int] = None  # Assuming best_time is an integer, can be None
    has_leaderboard: bool
    required_group_members: Optional[int] = None
    required_item_id: Optional[int] = None
    required_item_count: Optional[int] = None


# response = {
#     'id': 123,
#     'series': 99999,
#     'title': 'stuff',
#     'brief_description': 'brief',
# }
# mod = GetMissionModel(**response)
# print(mod)
# print(mod.brief_description)
