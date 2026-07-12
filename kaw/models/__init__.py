"""Provide models."""

from .collect_competition_rewards_model import CollectCompetitionRewardsModel
from .collect_user_quest_model import CollectUserQuestModel
from .collect_user_reward_model import CollectUserRewardModel
from .current_user_rewards_model import CurrentUserRewardsModel
from .drop_ally_model import DropAllyModel
from .enchant_model import EnchantModel
from .fight_eb_model import EpicBattleFightModel
from .fight_model import FightModel
from .get_achievements_model import Achievement, GetAchievementsModel
from .get_active_user_quests import GetActiveUserQuestsModel
from .get_allies_model import Ally, GetAlliesModel
from .get_ally_drop_value_model import GetAllyDropValueModel
from .get_battle_list_model import GetBattleListModel
from .get_blocked_users_model import GetBlockedUsersModel
from .get_competition_game_state_model import GetCompetitionGameStateModel
from .get_friends_model import GetFriendsModel
from .get_guild_model import GetGuildModel
from .get_mission_model import GetMissionModel
from .get_own_profile_model import GetOwnProfileModel
from .get_private_message_preview_model import GetPrivateMessagePreviewModel
from .get_products_model import GetProductsModel
from .get_profile_model import GetProfileModel
from .get_progress_model import GetProgressModel
from .get_target_model import GetTargetModel
from .get_user_quest_history_model import GetUserQuestHistoryModel, UserQuestHistory
from .get_user_quest_task_states_model import GetUserQuestTaskStatesModel
from .get_wall_posts_model import GetWallPostsModel
from .headers import (
    AuthenticatedRequestModel,
    AuthorizationHeadersModel,
    BaseRequestModel,
    HeadersModel,
    RequestModel,
)
from .history_user_rewards_model import HistoryUserRewardsModel
from .leave_guild_model import LeaveGuildModel
from .login_model import LoginModel
from .open_box_model import OpenBoxModel
from .poll_chat_model import PollChatModel
from .poll_notices_model import PollNoticesModel
from .poll_regen_model import PollRegenModel
from .purchase_ally_model import PurchaseAllyModel
from .purchase_building_model import PurchaseBuildingModel
from .purchase_land_model import PurchaseLandModel
from .request_join_model import RequestJoinModel
from .search_allies_model import SearchAlliesModel
from .set_status_message_model import SetStatusMessageModel
from .start_questline_model import StartQuestlineModel
from .transmute_model import TransmuteModel
from .upgrade_building_model import UpgradeBuildingModel
from .wrapper import many, to_model

__all__ = [
    "Achievement",
    "Ally",
    "AuthenticatedRequestModel",
    "AuthorizationHeadersModel",
    "BaseRequestModel",
    "CollectCompetitionRewardsModel",
    "CollectUserQuestModel",
    "CollectUserRewardModel",
    "CurrentUserRewardsModel",
    "DropAllyModel",
    "EnchantModel",
    "EpicBattleFightModel",
    "FightModel",
    "GetAchievementsModel",
    "GetActiveUserQuestsModel",
    "GetAlliesModel",
    "GetAllyDropValueModel",
    "GetBattleListModel",
    "GetBlockedUsersModel",
    "GetCompetitionGameStateModel",
    "GetFriendsModel",
    "GetGuildModel",
    "GetMissionModel",
    "GetOwnProfileModel",
    "GetPrivateMessagePreviewModel",
    "GetProductsModel",
    "GetProfileModel",
    "GetProgressModel",
    "GetTargetModel",
    "GetUserQuestHistoryModel",
    "GetUserQuestTaskStatesModel",
    "GetWallPostsModel",
    "HeadersModel",
    "HistoryUserRewardsModel",
    "LeaveGuildModel",
    "LoginModel",
    "OpenBoxModel",
    "PollChatModel",
    "PollNoticesModel",
    "PollRegenModel",
    "PurchaseAllyModel",
    "PurchaseBuildingModel",
    "PurchaseLandModel",
    "RequestJoinModel",
    "RequestModel",
    "SearchAlliesModel",
    "SetStatusMessageModel",
    "StartQuestlineModel",
    "TransmuteModel",
    "UpgradeBuildingModel",
    "UserQuestHistory",
    "many",
    "to_model",
]
