"""Account actions."""

import logging
import os
from typing import Any, Callable, Dict, Generic, TypeVar, Union

import requests

from .exceptions import FunctionCallValidationError
from .models import (
    AuthenticatedRequestModel,
    AuthorizationHeadersModel,
    HeadersModel,
    RequestModel,
)
from .request import Request
from .schema import Property, Route, Schema
from .session import OAuthSession

logger = logging.getLogger(__name__)


script_dir = os.path.dirname(os.path.abspath(__file__))
OPENAPI_SCHEMA = os.path.join(script_dir, "openapi", "openapi.yaml")


# OpenAPI to Python types.
types: Dict[str, Any] = {
    "integer": int,
    "string": str,
    "object": object,
    "array": list,
    "boolean": bool,
    "number": float,
}


T = TypeVar("T")


class FuncWrapper(Generic[T]):
    """Function wrapper providing a schema validation check at runtime.

    Attributes:
        requirements: Required arguments for the wrapped function.
        optionals: The optional arguments for the wrapped function.
        f: The function to wrap.
        name: Name of the wrapped function.
    """

    def __init__(
        self,
        deferred: Callable[..., Union[RequestModel, AuthenticatedRequestModel]],
        route: Route,
        f: Callable[..., T],  # paramspec!!!
        name: str,
    ) -> None:
        self.deferred = deferred
        self.route = route
        self.f = f
        self.name = name

    # TODO: Should this be a schema function?
    def _validate_call(self, **kwargs: Any) -> Any:  # noqa: ANN401
        """Validates the function call against the schema.

        Performs the following checks:
            - Asserts that all required arguments are present in the function call.
            - Asserts that the type of each required and optional argument in the
              function call is consistent with the type defined in the schema.
            - Asserts that no unknown arguments are in the function call. Unknown
              arguments are arguments that are not in the set {requirement U optionals}.

        Raises:
            FunctionCallValidationError: Validation failed.
        """

        def validate_argument(
            name: str,
            prop: Property,
            value: Any,  # noqa: ANN401
        ) -> bool:
            """Validates the argument against the schema.

            Validates that the type of the argument matches the type
            definition in the schema, and performs a value match for
            properties with enums.
            """
            expected_type = types[prop.type]
            if not isinstance(value, expected_type):
                raise FunctionCallValidationError(
                    f"Parameter: {name} expected type: {expected_type}, "
                    f"got: {type(value)}.",
                )
            if not prop.enum:
                return True

            if value not in prop.enum:
                raise FunctionCallValidationError(
                    f"Invalid argument to {name}: {value}",
                    f"The accepted options are: {prop.enum}",
                )

            return True

        properties = self.route.get_properties()
        required_properties = self.route.get_required_properties()

        for name, value in kwargs.items():
            if not (prop := properties.get(name, None)):
                raise FunctionCallValidationError(
                    f'Unknown field in the call to {self.name}: "{name}"',
                )
            validate_argument(name, prop, value)
            required_properties.pop(name, None)

        if required_properties:
            raise FunctionCallValidationError(
                f"{self.name}() missing arguments: {required_properties.keys()}",
            )

    def __call__(self, **kwargs: Any) -> T:  # noqa: ANN401
        """Call the wrapped function.

        Args:
            kwargs: The function arguments.
        """
        self._validate_call(**kwargs)
        model = self.deferred()
        return self.f(model=model, **kwargs)


class Router:
    """A Router that dynamically constructs requests from the schema.

    The router registers POST methods as instance methods on the class, where the name
    of the instance method is the "x-alias" defined in the schema.

    # TODO: Does it make more sense for the schema to perform the function argument
    #       validation?
    # TODO: Request() should probably be an interface and be injected.

    Attributes:
        session: The OAuth session for this router.
        schema: The parsed OpenAPI schema.
    """

    def __init__(
        self,
        session: OAuthSession,
        schema_path: str = OPENAPI_SCHEMA,
    ) -> None:
        """Initialize the class.

        Args:
            session: The OAuth session for this router.
            schema_path: Path to the OpenAPI schema.
        """
        self.session = session
        self.schema = Schema(schema_path)  # TODO: DI
        self.request = Request(
            self.schema.get_url(),
            requests.Session(),
        )  # TODO: DI - could init this with the proxy from User?
        self.register()

    def register(self) -> None:
        """Register the instance methods on the class from the schema.

        `functools.partial` is used to store state within the function wrapper.
        """

        def build_request_model(url: str) -> Callable[..., RequestModel]:
            def wrapper() -> RequestModel:
                data = {
                    "url": url,
                    "proxy": self.session.get_proxy(),
                    "headers": HeadersModel(**self.session.get_headers()),
                }
                return RequestModel.model_validate(data)

            return wrapper

        def build_auth_request_model(
            url: str,
        ) -> Callable[..., AuthenticatedRequestModel]:
            def wrapper() -> AuthenticatedRequestModel:
                data = {
                    "url": url,
                    "proxy": self.session.get_proxy(),
                    "headers": AuthorizationHeadersModel(
                        **self.session.get_headers_auth(),
                    ),
                }
                return AuthenticatedRequestModel.model_validate(data)

            return wrapper

        deferred: Callable[..., Union[RequestModel, AuthenticatedRequestModel]]

        routes = self.schema.get_routes()
        for url, route in routes.items():
            if not route.get_security():
                # TODO: Can we create the Pydantic model in the session?
                deferred = build_request_model(url)
            else:
                # TODO: Can we create the Pydantic model in the session?
                deferred = build_auth_request_model(url)
            alias = route.get_alias()
            f = FuncWrapper(deferred, route, self.request.post, alias)
            self.__setattr__(alias, f)

    def get_url(self, alias: str) -> str | None:
        """Get the remote URL for an Alias.

        Args:
            alias: The alias name.
        """
        if alias not in self.__dict__:
            return None
        wrapped = self.__dict__[alias]
        if not isinstance(wrapped, FuncWrapper):
            return None
        return wrapped.route.get_url()

    def __getattr__(self, name: str) -> Any:  # noqa: ANN401
        """Hack to suppress mypy warnings on the generated router methods."""
