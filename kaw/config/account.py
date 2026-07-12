"""Handler for account configuration files."""

import logging
from typing import Any, Dict, List, TypeVar

from pydantic import ValidationError

from .base import BaseConfig, JSONMixin, YAMLMixin
from .exceptions import ConfigValidationError
from .models import MainModel, UserConfigModel

logger = logging.getLogger(__name__)


BT = TypeVar("BT")


class AccountConfig(BaseConfig[MainModel]):
    """Configuration handler for JSON account configuration files.

    Validates both the existence of required information and the types
    of that information.
    """

    def load_model(self, data: Dict[str, Any]) -> MainModel:
        """Validate the configuration against the Pydantic model.

        Args:
            data: The JSON object to validate.
        """
        try:
            config = MainModel.model_validate(data)
        except ValidationError as e:
            msg = (
                "The account configuration file failed validation. "
                " See the required schema for more details: "
                "https://github.com/breid48/kaw/blob/main/README.md#accounts-file "
            )
            raise ConfigValidationError(msg) from e
        else:
            return config

    def get_accounts(self) -> List[UserConfigModel]:
        """Fetch the list of accounts loaded into models."""
        return list(self.config.root.values())


class AccountConfigJSON(JSONMixin, AccountConfig):
    """JSON account configure file handler."""


class AccountConfigYAML(YAMLMixin, AccountConfig):
    """YAML account configuration file handler."""
