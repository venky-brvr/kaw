# ruff: noqa
import os
import unittest
import yaml

from pathlib import Path
from unittest.mock import Mock, patch

from kaw.schema import Schema
from kaw.schema import Route


EXAMPLE_SCHEMA = os.path.join(Path(__file__).parent, "example_openapi_schema.yaml")


class TestSchema(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.schema = Schema(EXAMPLE_SCHEMA)
        return super().setUpClass()

    def test_init_calls_load(self):
        with patch("kaw.schema.Schema.load", new_callable=Mock) as mock:
            Schema(EXAMPLE_SCHEMA)
            mock.assert_called()

    def test_load_with_pathlike_object(self):
        class Test:
            def __fspath__(self):
                return EXAMPLE_SCHEMA

        schema = Schema(Test())
        self.assertTrue(schema.schema)

    def test_load_uses_safe_Load(self):
        with patch("yaml.safe_load", new_callable=Mock) as mock:
            mock.return_value = {"paths": []}
            Schema(EXAMPLE_SCHEMA)
            mock.assert_called()

    def test_schema_parses_properties(self):
        self.assertIsInstance(self.schema.get_routes(), dict)
        self.assertIn("/game/login/oauth/", self.schema.get_routes())
        self.assertEqual(
            self.schema.get_routes()["/game/login/oauth/"]
            .get_properties()["refresh_token"]
            .type,
            "string",
        )
        props = [
            "refresh_token",
            "username",
            "password",
            "version",
            "client_version",
            "channel_id",
            "client_id",
            "client_information",
            "scope",
            "client_secret",
            "bundle_id",
        ]
        for p in props:
            self.assertIn(
                p, self.schema.get_routes()["/game/login/oauth/"].get_properties()
            )
        # Make sure each property has a type declared.
        for _, route in self.schema.get_routes().items():
            for _, property in route.get_properties().items():
                self.assertTrue(property.type)

    def test_schema_parses_required_properties(self):
        required = ["instance_id", "target", "stage", "include_initialization_info"]
        self.assertEqual(
            list(
                self.schema.get_routes()["/game/group/mission/instance/get_target/"]
                .get_required_properties()
                .keys()
            ),
            required,
        )

    def test_properties(self):
        required = ["min_cost", "max_cost", "limit"]
        optional = ["offset"]
        properties = self.schema.get_routes()[
            "/game/user/search_clan_members_by_cost/"
        ].get_properties()
        required_properties = self.schema.get_routes()[
            "/game/user/search_clan_members_by_cost/"
        ].get_required_properties()
        for r in required:
            self.assertIn(r, required_properties)
        for o in optional:
            self.assertIn(o, properties)
            self.assertNotIn(o, required_properties)

    def test_type(self):
        self.assertEqual(
            self.schema.get_routes()["/game/user/get_clan/"]
            .get_properties()["profile_user_id"]
            .type,
            "integer",
        )
        self.assertEqual(
            self.schema.get_routes()["/game/login/oauth/"]
            .get_properties()["client_information"]
            .type,
            "object",
        )

    def test_get_url(self):
        self.assertEqual(self.schema.get_url(), "https://api.kingdomsatwar.com")

    def test_schema_parses_endpoints_with_no_request_body(self):
        entry = """
            paths:
                /game/poll/notices/:
                    post:
                        x-alias: poll_notices
                        tags:
                            - misc        
        """
        mocked_schema = yaml.safe_load(entry)

        with patch("yaml.safe_load", new_callable=Mock) as mock:
            mock.return_value = mocked_schema
            schema = self.schema.load()
            self.assertEqual(schema, mocked_schema)
            self.assertIn("/game/poll/notices/", self.schema.get_routes())

    def test_schema_loads_security_endpoints(self):
        entry = """
        components:
            securitySchemes:
                bearerAuth:
                description: B64 encoded access_token from /login/oauth/.
                type: http
                scheme: bearer
                bearerFormat: access_token
        paths:
            /game/poll/notices/:
                post:
                    x-alias: poll_notices
                    tags:
                        - misc
                    security:
                        - bearerAuth: []
        """
        mocked_schema = yaml.safe_load(entry)

        with patch("yaml.safe_load", new_callable=Mock) as mock:
            mock.return_value = mocked_schema
            schema = self.schema.load()
            self.assertEqual(schema, mocked_schema)
            self.assertIn("/game/poll/notices/", self.schema.get_routes())
            self.assertTrue(
                self.schema.get_routes()["/game/poll/notices/"].get_security()
            )

    def test_no_required_values(self):
        required = self.schema.get_routes()[
            "/game/poll/notices/"
        ].get_required_properties()
        self.assertFalse(required)
