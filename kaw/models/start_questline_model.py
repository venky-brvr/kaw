# ruff: noqa
from typing import List, Dict, Optional
from pydantic import BaseModel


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
    end_date: int
    collect_by_date: int
    collect_date: Optional[int]
    expire_date: int
    task_end_date: int
    completed: bool
    iteration: int
    selected_questlink_id: Optional[int]
    user_quest_tasks: Dict[int, UserQuestTask]


class QuestlineDialogue(BaseModel):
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


class StartQuestlineModel(BaseModel):
    user_quests: Dict[int, UserQuest]
    questline_dialogue: List[QuestlineDialogue]
