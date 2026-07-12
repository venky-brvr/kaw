# ruff: noqa
from pydantic import RootModel


class GetAllyDropValueModel(RootModel[int]):
    root: int
