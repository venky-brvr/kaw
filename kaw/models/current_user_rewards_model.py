# ruff: noqa
from pydantic import BaseModel

from .history_user_rewards_model import RewardInboxResult


class CurrentUserRewardsModel(BaseModel):
    user_reward_inbox_results: dict[str, RewardInboxResult]
    user_repeat_reward_inbox_results: dict[str, RewardInboxResult]
