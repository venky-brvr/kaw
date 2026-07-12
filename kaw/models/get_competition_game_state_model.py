# ruff: noqa
from pydantic import BaseModel
from typing import Dict
from .collect_competition_rewards_model import CompetitionInstance, CompetitionProgress


class GetCompetitionGameStateModel(BaseModel):
    competition_instances: Dict[str, CompetitionInstance]
    competition_progresses: Dict[str, CompetitionProgress]
