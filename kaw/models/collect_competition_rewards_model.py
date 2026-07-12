# ruff: noqa
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from .shared import PlayerPacket


class Progress(BaseModel):
    game_id: int
    competition_instance_id: int
    class_id: int
    division_id: int
    participant_id: int
    score: int
    rank: Optional[Any] = None
    last_updated_date: float


class CompetitionProgress(BaseModel):
    game_id: int
    user_id: int
    competition_instance_id: int
    participant_id: int
    class_id: int
    division_id: int
    state: int
    locked_levels_available: Optional[Any] = None
    levels_available: List[Any]
    levels_excluded: List[Any]
    levels_collected: List[int]
    last_collection_date: Optional[Any] = None
    last_updated_date: Optional[float] = None
    progress: Progress
    uncollected_levels: List[Any]


class Schedule(BaseModel):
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
    schedule: Schedule
    schedule_instance_id: int
    tag: int
    schedule_order: int
    randomized_property_id: Optional[Any] = None


class GameStateUpdate(BaseModel):
    competition_instances: Dict[str, CompetitionInstance]
    competition_progresses: Dict[str, CompetitionProgress]


class CollectCompetitionRewardsModel(BaseModel):
    game_state_update: GameStateUpdate
    player_packet: PlayerPacket
    competition_dialogue: List[Any]
