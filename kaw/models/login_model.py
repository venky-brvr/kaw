# ruff: noqa
from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel

from .collect_user_quest_model import Quest, UserQuest
from .get_guild_model import GuildInfo


class UserItem(BaseModel):
    id: int
    count: int
    expire_date: Optional[Any]
    world: int
    location: int
    last_modified: Optional[int] = None


class GameUser(BaseModel):
    user_id: int
    username: str
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[Any]
    class_id: int
    combined_stats: int
    guild_id: Optional[Any]


class UserBuilding(BaseModel):
    world: int
    location: int
    id: int
    level: int
    unit_count: int


class UserAchievement(BaseModel):
    id: int
    level: int
    last_updated: float


class LandMasks(BaseModel):
    land_id: int
    mask: int


class NextLandCosts(BaseModel):
    land_id: int
    cost: Optional[int]


class UserLand(BaseModel):
    land_masks: Dict[str, int]
    next_land_costs: Dict[str, Optional[int]]
    land_list: Optional[Any]
    next_land_cost: Optional[Any]


class BankAccount(BaseModel):
    balance: int
    points: int
    vault: int


class ClanStats(BaseModel):
    count: int
    max_count: int
    attack: int
    defense: int
    spy_attack: int
    spy_defense: int
    total_cost: int


class RewardItems(BaseModel):
    id: int
    quest_id: int
    category: int
    item_type: int
    item_id: int
    item_count: int


class Reward(BaseModel):
    id: int
    reward_type: int
    cut_off: int
    reward_items: Dict[str, int]
    guild_reward_items: Dict[str, int]
    reward_achievements: Dict[str, int]
    reward_points: int
    reward_balance: int
    name: str
    sort_rank: int
    title: str


class LeaderboardType(BaseModel):
    id: int
    type: int
    name: str
    is_prominent: bool
    sort_rank: int


class EventDialogue(BaseModel):
    id: int
    conversation_id: int
    npc_avatar_id: int
    section: int
    index: int
    category: int
    content: str
    heading: Optional[str]
    notification: Optional[str]
    source: int
    notification_type: Optional[int]


class EventInfo(BaseModel):
    id: int
    item_id: int
    name: str
    emergency_message: str
    url: str
    start_date: int
    end_date: int
    clean_up_date: int
    leaderboard_types: List[LeaderboardType]
    progress_bar: Optional[Any]
    rewards: List[Reward]
    requirements_json: str
    details: str
    npc_avatar_id: int
    asset_id: int
    event_dialogues: List[EventDialogue]
    start_reward_date: int
    is_guild_event: bool


class TopCollectorsProgress(BaseModel):
    rank: int
    progress: int


class EventsProgress(BaseModel):
    event_id: int
    is_guild_event: bool
    user_item_count: int
    guild_item_count: int
    current_rank: Optional[int]
    top_collectors_progress: Dict[str, int]
    current_reward_tier_id: Optional[int]
    reward_available: bool
    reward_collected: bool


class UnreadItem(BaseModel):
    game_id: int
    user_id: int
    unit_id: int
    unit_type: int
    is_unread: bool


class UserStorePromo(BaseModel):
    game_id: int
    user_id: int
    promo_track: str
    progression_level: int
    start_time: float
    end_time: Optional[float]
    product_id: str
    priority: int
    resource: str
    promo_type: Optional[Any]


class EmailMeta(BaseModel):
    email: str
    verified: bool
    consented: Optional[Any]


class LowlandStatsBuckets(BaseModel):
    bucket: int
    value: int


class LowlandClanStatsBuckets(BaseModel):
    bucket: int
    value: int


class Questline(BaseModel):
    id: int
    category: int
    sort_rank: int
    requirements_json: Optional[str]
    period_start_date: Optional[int]
    period_end_date: Optional[int]
    next_period_start_date: Optional[int]
    start_date: int
    end_date: int
    duration: Optional[int]
    interval: Optional[int]
    active: bool
    has_essential_questlinks: bool
    version: int
    quests: Dict[str, Quest]
    requirements_met: Optional[bool] = False


class FieldValue(BaseModel):
    value: Union[str, int, float]
    type: str


class HelpshiftContext(BaseModel):
    user_id: FieldValue
    public_ip_address: FieldValue
    total_value: FieldValue
    account_creation_date: FieldValue
    client_version: FieldValue
    recent_spend: FieldValue
    days_since_user_creation: FieldValue


class HelpshiftConfig(BaseModel):
    enableContactUs: str


class CompetitionSchedule(BaseModel):
    id: int
    game_id: int
    priority: int
    properties: Dict[str, Any]


class CompetitionInstance(BaseModel):
    game_id: int
    instance_id: int
    competition_id: int
    active_start_date: int
    active_end_date: int
    visible_start_date: int
    visible_end_date: int
    progression_start_date: int
    progression_end_date: int
    reward_start_date: int
    reward_end_date: int
    cooldown_end_date: int
    last_updated_date: int
    schedule: CompetitionSchedule
    schedule_instance_id: int
    tag: int
    schedule_order: int
    randomized_property_id: Optional[int]


class CompetitionProgress(BaseModel):
    game_id: int
    user_id: int
    competition_instance_id: int
    participant_id: int
    class_id: int
    division_id: int
    state: int
    locked_levels_available: Optional[Any]
    levels_available: List[Any]
    levels_excluded: List[Any]
    levels_collected: List[Any]
    last_collection_date: Optional[Any]
    last_updated_date: float
    progress: Dict[str, Any]
    uncollected_levels: List[Any]


class CompetitionState(BaseModel):
    competition_instances: Dict[str, CompetitionInstance]
    competition_progresses: Dict[str, CompetitionProgress]


class Restriction(BaseModel):
    world: int
    location: int
    location_group: Optional[int]


class CombinationMap(BaseModel):
    item_id: int
    conversion_id: int


class UpgradeMap(BaseModel):
    item_id: int
    conversion_id: int


class ComparativeAdvantageRewards(BaseModel):
    items: List[int]
    counts: List[int]


class DeconstructRewards(BaseModel):
    comparative_advantage_rewards: ComparativeAdvantageRewards
    rewards: Optional[Dict[str, int]] = None


class PurchaseRequiredItem(BaseModel):
    id: int
    count: int


class NewItem(BaseModel):
    id: int
    level: Optional[int]
    level_track_id: Optional[int] = None
    game_id: Optional[int]
    name: str
    description: str
    type: int
    sort_type: int
    cost: Optional[int] = 0
    points_cost: Optional[int] = 0
    conversion_map: Optional[dict] = None
    max_count: Optional[int] = 0
    active: bool
    active_start_date: Optional[int] = None
    active_end_date: Optional[int] = None
    activate_count: Optional[int] = None
    lifetime: Optional[int] = None
    gift: Optional[bool] = False
    sort_date: int
    restriction_groups: Optional[List[int]] = None
    max_active_count: Optional[int] = None
    base_id: Optional[int] = None
    base_max_count: Optional[int] = None
    restrictions: Optional[List[Restriction]] = []
    attack: Optional[float] = 0
    defense: Optional[float] = 0
    plunder: Optional[int] = 0
    net_worth: Optional[int] = None
    sort_rank: Optional[int] = None
    tradeable: bool = False
    percentage: Optional[int] = None
    spy_attack: Optional[float] = 0
    spy_defense: Optional[float] = 0
    box_cost_type: Optional[int] = None
    box_cost_amount: Optional[int] = None
    box_cost_item_id: Optional[int] = None
    buy_item_disabled: bool = False
    collection_pack_id: Optional[int] = None
    showcase_filter_type: Optional[int] = None
    unlock_achievement_id: Optional[int] = None
    unlock_achievement_level: Optional[int] = None
    pve_plunder: Optional[float] = None
    reward_cost: Optional[int] = None
    combination_map: Optional[Dict[str, CombinationMap]] = None
    transmute_to_id: Optional[int] = None
    transmute_from_id: Optional[int] = None
    daily_limit: Optional[int] = None
    purchase_required_items: Optional[list[Any]] = None
    upgrade_map: Optional[dict[str, UpgradeMap]] = None
    deconstruct: Optional[DeconstructRewards] = None


class LoginModel(BaseModel):
    offers_info: Optional[Any]
    game_user: GameUser
    user_items: Dict[str, List[UserItem]]
    user_item_updates: Optional[Any]
    user_buildings: List[UserBuilding]
    user_achievements: List[UserAchievement]
    user_land: UserLand
    bank_account: BankAccount
    clan_stats: ClanStats
    guild_info: GuildInfo
    last_regen: int
    server_time: float
    couple_info: Optional[Any]
    events_info: List[EventInfo]
    events_progress: List[EventsProgress]
    uncollected_rewards_count: int
    user_timer_boxes: List[Any]
    user_timer_pets: List[Any]
    user_companions: List[Any]
    user_companion_skins: List[Any]
    unread_items: List[UnreadItem]
    pinned_items: List[Any]
    user_timer_box_individual: Optional[Any]
    user_video_ad_remaining_watch_counts: Dict[str, int]
    version: int
    new_items: list[NewItem]
    new_buildings: List[Any]
    new_achievements: List[Any]
    new_wheel_rewards: List[Any]
    new_equipment_location_configs: List[Any]
    new_npc_avatars: List[Any]
    new_static_questlines: List[Any]
    new_collection_packs: List[Any]
    new_chat_channels: List[Any]
    new_companions: List[Any]
    new_companion_level_tracks: List[Any]
    new_companion_requirement_tracks: List[Any]
    new_companion_skins: List[Any]
    new_competitions: List[Any]
    new_marketplace_sections: List[Any]
    new_incrementer_items: List[Any]
    new_competition_randomized_properties: List[Any]
    tutorial: bool
    chat_ping_rate: int
    notices_ping_rate: int
    private_message_ping_rate: int
    group_mission_target_ping_rate: int
    group_mission_log_ping_rate: int
    notices_last_viewed_id: int
    regen_interval: int
    session_id: Optional[Any]
    media_domain: str
    last_viewed_world: int
    startup_notice: Optional[Any]
    ssk: Optional[Any]
    equipment_locations: List[Any]
    channels: List[int]
    use_ips: bool
    ssl_behaviour: int
    enable_pimd_dorm: bool
    total_number_of_lands: Optional[Any]
    video_reward_compensation: int
    wheel_spin_cost: int
    periodic_reward_next_collection_date: Optional[Any]
    allow_video_rewards: Optional[Any]
    user_store_promo: Optional[UserStorePromo] = None
    disable_happy_hour: bool
    video_ad_priority_list: List[Any]
    lowland_item_stats_buckets: Dict[str, int]
    lowland_clan_stats_buckets: Dict[str, int]
    questlines: Dict[int, Questline]
    user_quests: Dict[int, UserQuest]
    disable_pimd_dorm: bool
    quests_locked: bool
    show_new_event_button: bool
    disable_transmute: bool
    helpfish_polling_rate: int
    quest_task_state_ping_rate: int
    show_castle: bool
    group_announcement_enabled: bool
    showcase_filter: int
    showcase_sort: int
    showcase_sort_order_increasing: bool
    show_reward_inbox: bool
    show_chat_popup: bool
    group_avatar_enabled: bool
    show_review_prompt: bool
    chat_channels_enabled: bool
    chat_country_code: str
    gdpr_last_message_id: int
    party_enabled: bool
    show_arrow_item_id: int
    timer_item_max_slots: List[Any]
    user_buy_item_counts: List[Any]
    hide_pets: bool
    user_split_tests: Dict[str, Any]
    item_images_testing_config: List[Any]
    timer_item_points_conversion: Dict[str, int]
    websocket_domain: Optional[Any]
    email_meta: Optional[EmailMeta] = None
    competitions_ping_rate: int
    top_players_from_last_event: Optional[Any]
    next_video_available_time: Optional[Any]
    competition_state: CompetitionState
    competition_dialogues: List[Any]
    show_gdpr_dialog: bool
    hide_competition_winners: bool
    show_app_tracking: bool
    competition_config_information: Dict[str, Optional[int]]
    offer_wall_promo: int
    competition_score_type_cap_enabled: bool
    targeted_offers: Dict[str, Any]
    targeted_offer_popup: Optional[Any]
    account_deletion_request: Optional[Any]
    helpshift_context: HelpshiftContext
    helpshift_config: HelpshiftConfig
    rev_u_offer_wall_url: str
    video_ad_max_watch_counts: Dict[str, int]
    multi_dorm_rooms_enabled: Optional[Any]
    cross_promo_campaign: Optional[Any]
    refresh_token: str
    mac_algorithm: str
    expires_in: int
    access_token: str
    mac_key: str
    helpshift_enabled: bool
