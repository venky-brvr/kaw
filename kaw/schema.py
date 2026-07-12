"""Provides a helper class for interfacing with the OpenAPI schema.

The class is inteded to serve fast metadata lookups for each endpoint defined in the
schema.

The schema is expected to adhere to the following conventions:

- All endpoints, independent of their request structure, must have the following keys
  defined:

    post:
        x-alias: The alias of the endpoint given in snake_case.
                 This alias will become the name of the function exposed on "User"
                 objects for this endpoint.
        tags:
            - The grouping of this endpoint in the documentation.
        description: A description of what this endpoint does.

- If the request for an endpoint requires a body, it must have the following keys\
  defined:

    requestBody:
        content:
            application/x-www-form-urlencoded:
                schema:
                    type: object
                    required:
                        - A list of the required parameters.
                    properties:
                        property1:
                            type: The type of this property.
                            description: A description of what this property is.
                        property2:
                            etc.
"""

import os
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import (
    Any,
    Dict,
    List,
    NotRequired,
    Optional,
    Tuple,
    Type,
    TypedDict,
    cast,
)

import yaml

from .structs import JSONType


class SchemaType(str, Enum):
    """Schema property types."""

    INTEGER = "integer"
    STRING = "string"
    OBJECT = "object"
    ARRAY = "array"
    BOOLEAN = "boolean"
    NUMBER = "number"


class PropertyInfo(TypedDict):
    """Properties defined on each request parameter."""

    type: str
    description: str
    example: NotRequired[str]


@dataclass
class Property:
    """A request body property."""

    name: str
    type: SchemaType
    description: str
    required: Optional[bool] = False
    properties: Optional["Property"] = (
        None  # TODO: This should be a list of properties? Ie: oauth?
    )
    default: Optional[str] = None
    example: Optional[str] = None
    enum: Optional[List[str]] = None


class Route:
    """An object representing an endpoint in the schema.

    Attributes:
        url: The partial URL of the route.
        data: The OpenAPI data for the route.
        alias: The alias of the endpoint.
        description: The description of the endpoint.
        method: The HTTP method.
        security: The security schema implemented by the endpoint.
        properties: The properties of the request body.
    """

    def __init__(self, url: str, method: str, data: Dict[Any, Any]) -> None:
        self.url = url
        self.data = data
        self.alias = str(data["x-alias"])
        self.description = data.get("description")
        self.method = method
        self.security: Dict[str, Any] = data.get("security") or {}
        self.properties: Dict[str, Property] = self.parse_properties()

    def _create_property_from_schema(self, key: str) -> Tuple[str, Property]:
        """Create a property from the schema.

        Args:
            key: The name of the property.

        Returns:
            tuple: Property name, parsed property object.
        """
        schema = self.get_request_schema()
        data = schema["properties"][key]

        try:
            required = schema["required"]
        except KeyError as e:
            raise KeyError(
                f"The schema definition for {self.url} does not "
                "define its required fields.",
            ) from e

        if required and key in required:
            data["required"] = True

        data["name"] = key

        try:
            prop = Property(**data)
        except TypeError as e:
            raise TypeError(
                f"Failed to parse the schema definition for {self.url}: {e}",
            ) from e

        return key, prop

    def parse_properties(self) -> Dict[str, Property]:
        """Create property objects for each of the properties defined on the route.

        Returns:
            dict: Property name, parsed property objects.
        """
        if "requestBody" not in self.data:
            return {}

        schema = self.get_request_schema()

        properties = dict(
            map(self._create_property_from_schema, schema["properties"]),
        )
        return properties

    @classmethod
    def from_schema(cls: Type["Route"], url: str, data: Dict[Any, Any]) -> "Route":
        """Parse the route from the OpenAPI schema.

        Args:
            url: The URL of the endpoint.
            data: The schema data for the endpoint. This contains the contents of
              the schema contained within the definition of the endpoint.

              For example, data might look like:

              {
                  "post": {
                      "x-alias": "poll_notices",
                      "tags": ["misc"],
                      "security": {
                          "bearerAuth": []
                      }
                  }
              }

        Returns:
            self: The parsed Route.
        """
        method, info = next(iter(data.items()))
        route = cls(url, method, info)
        return route

    def get_request_schema(self) -> Dict[str, Any]:
        """Return the schema of the request body specification.

        Returns:
            dict: Dictionary with type, required and property keys.
        """
        schema = self.data["requestBody"]["content"][
            "application/x-www-form-urlencoded"
        ]["schema"]
        return cast(Dict[str, Any], schema)

    def get_properties(self) -> Dict[str, Property]:
        """Return the request body properties of the endpoint."""
        return self.properties

    def get_required_properties(self) -> Dict[str, Property]:
        """Return the required request body properties of the endpoint."""
        return {name: prop for name, prop in self.properties.items() if prop.required}

    def get_url(self) -> str:
        """Get the URL of the endpoint.

        This is the partial URL that proceeds the base url segment of
        the URL.
        """
        return self.url

    def get_alias(self) -> str:
        """Return the alias of the endpoint.

        Given by the "x-alias" tag.
        """
        return self.alias

    def get_description(self) -> str | None:
        """Return the description of the endpoint."""
        return self.description

    def get_security(self) -> Dict[str, Any]:
        """Return the security schema implemented by the endpoint."""
        return self.security


class Schema:
    """A simple OpenAPI schema parser.

    Builds and stores routes which represent
    """

    def __init__(self, path: str | os.PathLike[str]) -> None:
        """Initialize the schema.

        Args:
            path (str): Path to the OpenAPI YAML file.
        """
        self.path = path
        self.routes: Dict[str, Route] = {}  # Dict mapping str to Route objects.
        self.schema: JSONType = self.load()

    def load(self, schema_path: str | os.PathLike[str] | None = None) -> JSONType:
        """Load the schema and parse the properties defined on each endpoint.

        Args:
            schema_path: Either a string or an object implementing the os.PathLike
                         protocol.
        """
        if not schema_path:
            schema_path = self.path

        if isinstance(schema_path, os.PathLike):
            schema_path = os.fspath(schema_path)

        with Path(schema_path).open() as f:
            schema = cast(JSONType, yaml.safe_load(f))

        for url in schema["paths"]:
            data = schema["paths"][url]
            route = Route.from_schema(url, data)
            self.routes[url] = route

        return schema

    def get_url(self) -> str:
        """Return the primary server URL defined in the schema."""
        return cast(str, self.schema["servers"][0]["url"])

    def get_routes(self) -> Dict[str, Route]:
        """Return the dictionary of route objects."""
        return self.routes
