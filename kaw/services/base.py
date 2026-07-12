from abc import ABC
from typing import Any


class Service(ABC):
    def __init__(self): ...

    @classmethod
    def register(cls, register: dict[str, Any]):
        service = cls()
        register[service] = service.name
