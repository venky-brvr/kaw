"""Base classes for JSON and YAML configuration handlers."""

import json
import os
from abc import ABC, ABCMeta, abstractmethod
from io import TextIOWrapper
from pathlib import Path
from typing import Any, ClassVar, Dict, Generic, Optional, TypeVar, Union

import yaml


class Singleton(ABCMeta):
    """Singleton metaclass."""

    _instances: ClassVar[Dict[Any, Any]] = {}

    def __call__(cls, *args: Any, **kwargs: Any) -> Any:  # noqa: ANN401
        """Fetch an instance of the class."""
        if cls not in cls._instances:
            obj = super().__call__(*args, **kwargs)
            cls._instances[cls] = obj
        return cls._instances[cls]


def read_file(file_object: TextIOWrapper) -> str:
    """Functional read wrapper."""
    return file_object.read()


BT = TypeVar("BT")


class BaseConfig(ABC, Generic[BT], metaclass=Singleton):
    """Context configuration handler."""

    loader: Any = read_file

    def __init__(self, path: Union[str, os.PathLike[str]]) -> None:
        self.path = path
        self.config: BT = self.load(path)

    def load(self, path: Optional[Union[str, os.PathLike[str]]] = None) -> BT:
        """Load the context..

        Args:
            path: The path to the context file.
        """
        if not path:
            path = self.path
        if isinstance(path, os.PathLike):
            path = os.fspath(path)
        filename = Path(path)
        contents = self.read(filename)
        if not contents:
            raise ValueError("cannot use an empty config file.")
        self.config = self.load_model(contents)
        return self.config

    def read(self, file: Path) -> Any:  # noqa: ANN401
        """Read the contents of the file using the prescribed loader.

        Args:
            file: A path object wrapping the file.
        """
        with file.open(mode="r") as f:
            return self.__class__.loader(f)

    @abstractmethod
    def load_model(self, data: Any) -> BT:  # noqa: ANN401
        """Define some validation steps on the configuration.

        Args:
            data: The JSON object to validate.
        """
        ...

    def __str__(self) -> str:
        """Display the underlying config."""
        return str(self.config)


class YAMLMixin:
    """Base class for YAML configuration handlers."""

    loader = yaml.safe_load


class JSONMixin:
    """Base class for JSON configuration handlers."""

    loader = json.load
