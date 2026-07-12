"""TODO.

```

"""

import os
from typing import Any, Optional, Union

from pydantic import ValidationError

from .base import BaseConfig, JSONMixin, YAMLMixin
from .exceptions import ConfigValidationError
from .models import SettingsModel


class SettingsConfig(BaseConfig[SettingsModel]):
    """Handler for library configuration settings."""

    def load_model(self, data: Any) -> SettingsModel:  # noqa: ANN401
        """Validate the configuration against the Pydantic model.

        Args:
            data: The JSON object to validate.
        """
        try:
            config = SettingsModel.model_validate(data)
        except ValidationError as e:
            msg = (
                "The settings config file failed validation. "
                " See the required schema for more details: "
                "https://github.com/breid48/kaw/blob/main/README.md#Settings "
            )
            raise ConfigValidationError(msg) from e
        else:
            return config


class SettingsConfigJSON(JSONMixin, SettingsConfig):
    """JSON settings configure file handler."""


class SettingsConfigYAML(YAMLMixin, SettingsConfig):
    """YAML settings configuration file handler."""


def get_settings(
    path: Optional[Union[str, os.PathLike[str]]] = None,
    type_: str = "yaml",
) -> Union[SettingsConfigJSON, SettingsConfigYAML]:
    """Authorization context factory proxy function.

    Args:
        path: The path to the context file. Defaults to None. Resolves the path
              from the environments 'SETTINGS_CONFIG' variable if exists, otherwise uses
              'settings.yaml'.
        type_: The type of context to initialize. Either "json" or "yaml".

    Returns:
        SettingsConfig: The settings singleton object.
    """
    path = path if path else os.getenv("SETTINGS_CONFIG", "settings.yaml")
    if type_ == "yaml":
        return SettingsConfigYAML(path)
    return SettingsConfigJSON(path)


settings = get_settings()
