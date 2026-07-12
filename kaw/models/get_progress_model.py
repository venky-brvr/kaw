# ruff: noqa
from typing import Dict, Optional
from pydantic import BaseModel


class GetProgressModel(BaseModel):
    event_id: int
    is_guild_event: bool
    user_item_count: int
    guild_item_count: int
    current_rank: Optional[int]
    top_collectors_progress: Dict[int, int]
    current_reward_tier_id: Optional[int]
    reward_available: bool
    reward_collected: bool
