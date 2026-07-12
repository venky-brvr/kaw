from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class Restriction(BaseModel):
    world: int
    location: int
    location_group: Optional[int]


class Item(BaseModel):
    id: int
    level: Optional[int] = None
    level_track_id: Optional[int] = None
    game_id: int
    name: str
    description: str
    type: int
    sort_type: int
    cost: int
    points_cost: Optional[int] = None
    conversion_map: Optional[Any]
    max_count: int
    active: bool
    active_start_date: Optional[int]
    active_end_date: Optional[int]
    activate_count: Optional[int]
    lifetime: Optional[int]
    gift: bool
    sort_date: int
    restriction_groups: Optional[List[Any]] = None
    max_active_count: Optional[int] = None
    base_id: Optional[int]
    base_max_count: Optional[int] = None
    restrictions: Optional[List[Restriction]] = None
    attack: int
    defense: int
    plunder: Optional[int] = None
    net_worth: Optional[int] = None
    percentage: int
    spy_attack: int
    pve_plunder: Optional[int] = None
    reward_cost: Optional[int] = None
    spy_defense: int
    buy_item_disabled: Optional[bool] = None
    sell_item_disabled: Optional[bool] = None
    unlock_achievement_id: Optional[int] = None
    unlock_achievement_level: Optional[int] = None


class UserItem(BaseModel):
    game_id: int
    user_id: int
    item: Item
    level: int
    count: int
    world: int
    location: int
    expire_date: Optional[int]
    last_modified: Optional[int] = None


class BankAccount(BaseModel):
    balance: int
    points: int
    vault: int


class UserQuestTask(BaseModel):
    id: int
    user_quest_id: int
    task_id: int
    progress_type: int
    progress_amount: int
    progress_id: int


class UserQuest(BaseModel):
    id: int
    user_id: int
    quest_id: int
    questline_id: int
    start_date: float
    end_date: float
    collect_by_date: Optional[int] = None
    collect_date: Optional[float]
    expire_date: float
    task_end_date: float
    completed: bool
    iteration: int
    selected_questlink_id: Optional[int]
    user_quest_tasks: Dict[str, UserQuestTask]


class Reward(BaseModel):
    id: int
    quest_id: int
    category: int
    item_type: int
    item_id: int
    item_count: int


class QuestTask(BaseModel):
    id: int
    quest_id: int
    sort_rank: int
    optional: bool
    initial_source: int
    progress_type: int
    progress_id: int
    progress_goal: int
    progress_parameter_json: Optional[Any]
    summary: str
    details: str


class Quest(BaseModel):
    id: int
    questline_id: int
    category: int
    sort_rank: int
    asset_id: int
    duration: Optional[int]
    min_tasks_completed: int
    success_quest_id: Optional[int]
    start_costs: List[Any]
    collect_costs: List[Any]
    rewards: List[Reward]
    invisible_rewards: List[Any]
    unrewards: List[Any]
    summary: str
    details: str
    success_message: str
    failure_message: str
    auto_start: bool
    questlinks: List[Any]
    tasks: Dict[str, QuestTask]


class CollectUserQuestModel(BaseModel):
    user_quests: Dict[str, UserQuest]
    next_user_quest_id: Optional[int] = None
    user_items: Dict[str, UserItem]
    bank_account: BankAccount
    user_achievements: List[Any]
    events_progress: List[Any]
    collected_user_quest: Optional[UserQuest]
    collected_quest: Optional[Quest]
    show_review_prompt: bool
    questline_version: Optional[int]
