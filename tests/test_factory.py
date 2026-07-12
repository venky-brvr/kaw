# ruff: noqa
import unittest
import json
from unittest.mock import Mock, patch
from os.path import join, dirname

from kaw.factory import UserFactory
from kaw.user import User
from kaw.config import UserConfigModel


# TODO: Constants for all of the strings in these tests.


class TestFactory(unittest.TestCase):

    def setUp(self):
        self.config_file = join(dirname(__file__), "example.account.json")
        with open(self.config_file, "r") as f:
            self.config = json.load(f)
        self.factory = UserFactory()
        self.test_id = "test"

    def test_register(self):
        mock = Mock()
        self.factory.register(self.test_id, mock)
        self.assertIn(self.test_id, self.factory.registry)
        self.assertEqual(self.factory.registry[self.test_id], mock)

    def test_create_creates_object_instance(self):
        mock = Mock()  # Mocked object to create.
        self.factory.register(self.test_id, mock)
        for email, config in self.config.items():
            config["type"] = self.test_id
            self.factory.create(config=UserConfigModel(**config), context=None)
            config.pop("type")
            mock.assert_called_with(context=None, **config)

    def test_create_routes_correct_proxy(self):
        mock = Mock()  # Mocked object to create.
        self.factory.register(self.test_id, mock)
        for email, config in self.config.items():
            proxy = config["proxy"]
            config["type"] = self.test_id
            self.factory.create(config=UserConfigModel(**config), context=None)
            config.pop("type")
            self.assertEqual(proxy, mock.call_args.kwargs["proxy"])

    def test_discovery_raises_on_no_override(self):
        class NonOverrideSubclass(User):
            pass

        members = [("User", User), ("NonOverrideSubclass", NonOverrideSubclass)]
        with patch("inspect.getmembers", new_callable=Mock) as mock:
            mock.return_value = members
            with self.assertRaises(ValueError):
                UserFactory()

    def test_discovery_raises_on_non_unique_override(self):
        class NonOverrideSubclass(User):
            id_ = "user"
            pass

        members = [("User", User), ("NonOverrideSubclass", NonOverrideSubclass)]
        with patch("inspect.getmembers", new_callable=Mock) as mock:
            mock.return_value = members
            with self.assertRaises(ValueError):
                UserFactory()

    def test_discovery_registers_subclasses(self):
        class NonOverrideSubclass(User):
            id_ = "subclass"
            pass

        members = [("User", User), ("NonOverrideSubclass", NonOverrideSubclass)]
        with patch("inspect.getmembers", new_callable=Mock) as mock:
            mock.return_value = members
            factory = UserFactory()
            self.assertEqual(factory.registry["subclass"], NonOverrideSubclass)

    def test_discovery_registers_multiple_objects(self):
        class NonOverrideSubclass(User):
            id_ = "subclass"
            pass

        members = [("User", User), ("NonOverrideSubclass", NonOverrideSubclass)]
        with patch("inspect.getmembers", new_callable=Mock) as mock:
            mock.return_value = members
            factory = UserFactory()
            self.assertEqual(factory.registry["subclass"], NonOverrideSubclass)
            self.assertEqual(factory.registry["user"], User)


if __name__ == "__main__":
    unittest.main()
