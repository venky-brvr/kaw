"""TODO.

```

"""

import os
from typing import Any, Literal, Optional, Union, overload

from pydantic import ValidationError

from .base import BaseConfig, JSONMixin, YAMLMixin
from .exceptions import ConfigValidationError
from .models import AuthContextModel


class AuthContext(BaseConfig[AuthContextModel]):
    """Authorization context."""

    def load_model(self, data: Any) -> AuthContextModel:  # noqa: ANN401
        """Validate the configuration against the Pydantic model.

        Args:
            data: The JSON object to validate.
        """
        try:
            config = AuthContextModel.model_validate(data)
        except ValidationError as e:
            msg = (
                "The authorization context file failed validation. "
                " See the required schema for more details: "
                "https://github.com/breid48/kaw/blob/main/README.md#Context "
            )
            raise ConfigValidationError(msg) from e
        else:
            return config


class AuthContextJSON(JSONMixin, AuthContext):
    """JSON authorization context handler."""


class AuthContextYAML(YAMLMixin, AuthContext):
    """YAML authorization context handler."""


@overload
def get_auth_context(
    path: Optional[Union[str, os.PathLike[str]]] = None,
    type_: Literal["yaml"] = "yaml",
) -> AuthContextYAML: ...


@overload
def get_auth_context(
    path: Optional[Union[str, os.PathLike[str]]] = None,
    type_: Literal["json"] = "json",
) -> AuthContextJSON: ...


def get_auth_context(
    path: Optional[Union[str, os.PathLike[str]]] = None,
    type_: str = "yaml",
) -> Union[AuthContextYAML, AuthContextJSON]:
    """Authorization context factory proxy function.

    Args:
        path: The path to the context file. Defaults to None. Resolves the path
              from the environments 'AUTH_CONTEXT' variable if exists, otherwise uses
              'auth.context.yaml'.
        type_: The type of context to initialize. Either "json" or "yaml".

    Returns:
        The authorization context singleton object.
    """
    path = path if path else os.getenv("AUTH_CONTEXT", "auth.context.yaml")
    if type_ == "yaml":
        return AuthContextYAML(path)
    return AuthContextJSON(path)
