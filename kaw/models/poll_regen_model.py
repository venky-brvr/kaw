# ruff: noqa
from datetime import datetime
from typing import Any, Dict, Optional, List

from pydantic import BaseModel, ConfigDict


class UserBuildings(BaseModel):
    world: int
    location: int
    id: int
    level: int
    unit_count: int


class PollRegenModel(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    offers_info: Optional[Dict[str, Any]] = None
    game_user: Optional[Dict[str, Any]] = None
    user_items: Optional[Dict[str, Any]] = None
    user_item_updates: Optional[Dict[str, Any]] = None
    user_buildings: Optional[List[UserBuildings]] = None
    user_achievements: Optional[Dict[str, Any]] = None
    user_land: Optional[Dict[str, Any]] = None
    bank_account: Optional[Dict[str, Any]] = None
    clan_stats: Optional[Dict[str, Any]] = None
    guild_info: Optional[Dict[str, Any]] = None
    last_regen: Optional[int] = None
    server_time: Optional[float] = None
    couple_info: Optional[Dict[str, Any]] = None
    events_info: Optional[Dict[str, Any]] = None
    events_progress: Optional[Dict[str, Any]] = None
    uncollected_rewards_count: Optional[int] = None
    user_timer_boxes: Optional[Dict[str, Any]] = None
    user_timer_pets: Optional[Dict[str, Any]] = None
    user_companions: Optional[Dict[str, Any]] = None
    user_companion_skins: Optional[Dict[str, Any]] = None
    unread_items: Optional[Dict[str, Any]] = None
    pinned_items: Optional[Dict[str, Any]] = None
    user_timer_box_individual: Optional[Dict[str, Any]] = None
    user_video_ad_remaining_watch_counts: Optional[Dict[str, Any]] = None


# if __name__ == "__main__":
#   j = {
#     "offers_info": None,
#     "game_user": None,
#     "user_items": None,
#     "user_item_updates": None,
#     "user_buildings": [
#       {
#         "world": 1,
#         "location": 4096,
#         "id": 1,
#         "level": 3,
#         "unit_count": 0
#       },
#       {
#         "world": 3,
#         "location": 1,
#         "id": 120,
#         "level": 1,
#         "unit_count": 975
#       },
#       {
#         "world": 3,
#         "location": 2,
#         "id": 122,
#         "level": 1,
#         "unit_count": 14000
#       },
#       {
#         "world": 4,
#         "location": 1,
#         "id": 125,
#         "level": 10,
#         "unit_count": 1100
#       },
#       {
#         "world": 4,
#         "location": 2,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 4,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 8,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 16,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 32,
#         "id": 126,
#         "level": 10,
#         "unit_count": 1200
#       },
#       {
#         "world": 4,
#         "location": 64,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 128,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 256,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 512,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 1024,
#         "id": 127,
#         "level": 10,
#         "unit_count": 1100
#       },
#       {
#         "world": 4,
#         "location": 2048,
#         "id": 125,
#         "level": 10,
#         "unit_count": 1100
#       },
#       {
#         "world": 4,
#         "location": 4096,
#         "id": 127,
#         "level": 10,
#         "unit_count": 1100
#       },
#       {
#         "world": 4,
#         "location": 8192,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 16384,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 32768,
#         "id": 127,
#         "level": 10,
#         "unit_count": 1100
#       },
#       {
#         "world": 4,
#         "location": 65536,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 131072,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 262144,
#         "id": 126,
#         "level": 10,
#         "unit_count": 1200
#       },
#       {
#         "world": 4,
#         "location": 524288,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 1048576,
#         "id": 125,
#         "level": 10,
#         "unit_count": 1100
#       },
#       {
#         "world": 4,
#         "location": 2097152,
#         "id": 126,
#         "level": 10,
#         "unit_count": 1200
#       },
#       {
#         "world": 4,
#         "location": 4194304,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 8388608,
#         "id": 128,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 4,
#         "location": 16777216,
#         "id": 127,
#         "level": 10,
#         "unit_count": 1100
#       },
#       {
#         "world": 5,
#         "location": 1,
#         "id": 140,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 5,
#         "location": 2,
#         "id": 138,
#         "level": 9,
#         "unit_count": 1175
#       },
#       {
#         "world": 5,
#         "location": 4,
#         "id": 138,
#         "level": 8,
#         "unit_count": 1150
#       },
#       {
#         "world": 5,
#         "location": 8,
#         "id": 140,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 5,
#         "location": 16,
#         "id": 138,
#         "level": 8,
#         "unit_count": 1150
#       },
#       {
#         "world": 5,
#         "location": 32,
#         "id": 138,
#         "level": 8,
#         "unit_count": 1150
#       },
#       {
#         "world": 5,
#         "location": 64,
#         "id": 140,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 5,
#         "location": 128,
#         "id": 139,
#         "level": 8,
#         "unit_count": 1050
#       },
#       {
#         "world": 5,
#         "location": 256,
#         "id": 140,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 5,
#         "location": 512,
#         "id": 140,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 5,
#         "location": 1024,
#         "id": 139,
#         "level": 9,
#         "unit_count": 1075
#       },
#       {
#         "world": 5,
#         "location": 2048,
#         "id": 140,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 5,
#         "location": 4096,
#         "id": 139,
#         "level": 8,
#         "unit_count": 1050
#       },
#       {
#         "world": 5,
#         "location": 8192,
#         "id": 137,
#         "level": 8,
#         "unit_count": 1050
#       },
#       {
#         "world": 5,
#         "location": 16384,
#         "id": 140,
#         "level": 9,
#         "unit_count": 22000
#       },
#       {
#         "world": 5,
#         "location": 32768,
#         "id": 140,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 5,
#         "location": 65536,
#         "id": 140,
#         "level": 10,
#         "unit_count": 23000
#       },
#       {
#         "world": 5,
#         "location": 131072,
#         "id": 140,
#         "level": 9,
#         "unit_count": 22000
#       },
#       {
#         "world": 5,
#         "location": 262144,
#         "id": 138,
#         "level": 8,
#         "unit_count": 1150
#       },
#       {
#         "world": 5,
#         "location": 524288,
#         "id": 140,
#         "level": 9,
#         "unit_count": 22000
#       },
#       {
#         "world": 6,
#         "location": 1,
#         "id": 158,
#         "level": 5,
#         "unit_count": 6500
#       },
#       {
#         "world": 6,
#         "location": 2,
#         "id": 158,
#         "level": 5,
#         "unit_count": 6500
#       },
#       {
#         "world": 6,
#         "location": 4,
#         "id": 158,
#         "level": 5,
#         "unit_count": 6500
#       },
#       {
#         "world": 6,
#         "location": 8,
#         "id": 158,
#         "level": 5,
#         "unit_count": 6500
#       },
#       {
#         "world": 6,
#         "location": 16,
#         "id": 158,
#         "level": 5,
#         "unit_count": 6500
#       },
#       {
#         "world": 6,
#         "location": 32,
#         "id": 158,
#         "level": 5,
#         "unit_count": 6500
#       },
#       {
#         "world": 6,
#         "location": 64,
#         "id": 158,
#         "level": 5,
#         "unit_count": 6500
#       },
#       {
#         "world": 6,
#         "location": 128,
#         "id": 158,
#         "level": 5,
#         "unit_count": 6500
#       },
#       {
#         "world": 7,
#         "location": 1,
#         "id": 164,
#         "level": 5,
#         "unit_count": 8750
#       },
#       {
#         "world": 7,
#         "location": 2,
#         "id": 164,
#         "level": 5,
#         "unit_count": 8750
#       },
#       {
#         "world": 7,
#         "location": 4,
#         "id": 164,
#         "level": 5,
#         "unit_count": 8750
#       },
#       {
#         "world": 7,
#         "location": 8,
#         "id": 162,
#         "level": 5,
#         "unit_count": 1625
#       },
#       {
#         "world": 7,
#         "location": 16,
#         "id": 164,
#         "level": 5,
#         "unit_count": 8750
#       },
#       {
#         "world": 7,
#         "location": 32,
#         "id": 164,
#         "level": 3,
#         "unit_count": 7250
#       },
#       {
#         "world": 7,
#         "location": 16777216,
#         "id": 164,
#         "level": 5,
#         "unit_count": 8750
#       }
#     ],
#     "user_achievements": None,
#     "user_land": None,
#     "bank_account": None,
#     "clan_stats": None,
#     "guild_info": None,
#     "last_regen": 1712547280,
#     "server_time": 1712547281.284648,
#     "couple_info": None,
#     "events_info": None,
#     "events_progress": None,
#     "uncollected_rewards_count": None,
#     "user_timer_boxes": None,
#     "user_timer_pets": None,
#     "user_companions": None,
#     "user_companion_skins": None,
#     "unread_items": None,
#     "pinned_items": None,
#     "user_timer_box_individual": None,
#     "user_video_ad_remaining_watch_counts": None
#   }
#   m = PollRegenModel(**j)
#   print(m)

# """
# def validate_me(self) -> MyPydanticModel:
#     res = {
#         "field1": "109.5",
#         "field2": "98.5",
#     }
#     return res
# """
# print('\n')
# print(m.last_regen)
