# ruff: noqa
import json
import unittest
import urllib.parse
from contextlib import suppress
from pathlib import Path
from unittest.mock import Mock, MagicMock, call, patch
from os.path import dirname, join
from requests import PreparedRequest, Response

from pydantic import ValidationError

from kaw.config import AuthContextYAML
from kaw.user import User, DISABLE_2FA
from kaw.models import (
    AuthenticatedRequestModel,
    AuthorizationHeadersModel,
    RequestModel,
    HeadersModel,
)
from kaw.parser import parser
from kaw.request import Request
from kaw.pool import AccountPool
from kaw.schema import Schema


context_file = join(dirname(__file__), "example.auth.context.yaml")
config_file = join(dirname(__file__), "example.account.json")
schema_file = join(Path(__file__).parent, "example_openapi_schema.yaml")


class TestUser(unittest.TestCase):
    mock: Mock

    @classmethod
    def setUpClass(cls):
        # Mock the request object.
        cls.mocked_response = {"result": "Mocked"}
        with patch.object(Request, "post") as mock:
            cls.mock = mock
            cls.pool = AccountPool(config_file, context_file)
            cls.pool.load()
            cls.mock.return_value = cls.mocked_response
        cls.test_account = cls.pool.query("email", "teansrisotto1@verizonmail.ca")[0]

        cls.user_attributes = {
            "email": "test_email",
            "password": "test_password",
            "proxy": "http://asdasdasdda:wefwfwefwe@123.45.6.789:80",
            "device_id": "test_device_id",
            "client_information": "test_client_information",
            "refresh_token": "test_refresh_token",
            "clan_name": "test_clan_name",
            "last_applied": 100010001,  # TODO: this is actually a dictionary. this shouldnt of worked before - failed pydantic model?
            "newsfeed_last_viewed": 11111111,
            "sleep_time_start": 20,
            "sleep_time_end": 5,
            "context": AuthContextYAML(context_file),
        }
        data = {
            "access_token": "test_access_token",
            "refresh_token": "test_refresh_token",
            "username": "test_username",
            "user_id": "test_user_id",
            "gold": 1,
            "showcase": "test_showcase",
            "banner": "test_banner",
            "health_crystals": 2,
            "nobility": 3,
            "ally_value": 4,
            "current_guild_name": "test_current_guild_name",
            "current_guild_id": 5,
            "equipment": [1, 2, 3],
        }
        cls.auth_headers = {
            "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "Accept-Language": "en-US",
            "user-agent": "kawdroid/326",
            "Host": "api.kingdomsatwar.com:443",
            "Connection": "Keep-Alive",
            "Authorization": "Bearer test_access_token",
        }
        cls.proxy = "http://asdasdasdda:wefwfwefwe@123.45.6.789:80"
        cls.user_model = AuthenticatedRequestModel(
            proxy="http://asdasdasdda:wefwfwefwe@123.45.6.789:80",
            url="/game/",
            headers=AuthorizationHeadersModel(**cls.auth_headers),
        )
        mock_response = Response()
        mock_response._content = b'{"response": "mocked"}'

        mock = Mock()
        cls.user_mock = mock
        cls.user = User(**cls.user_attributes)
        cls.user.data.__dict__.update(data)
        # Game actions now require a logged-in account (see kaw.guards).
        cls.user.logged_in = True
        cls.user_mock.return_value = mock_response
        cls.user.router.request.session.send = mock

    def test_headers_parses_user_agent_from_context(self):
        headers = self.user.get_headers_auth()
        self.assertEqual(headers["user-agent"], "kawdroid/326")

    def test_headers_substitutes_token_from_user_data(self):
        headers = self.user.get_headers_auth()
        self.assertEqual(headers["Authorization"], "Bearer test_access_token")

    def test_headers_general(self):
        headers = self.user.get_headers()
        self.assertEqual(
            headers["Content-Type"], "application/x-www-form-urlencoded;charset=utf-8"
        )
        self.assertEqual(headers["Accept"], "application/json")
        self.assertEqual(headers["Accept-Encoding"], "gzip")
        self.assertEqual(headers["Accept-Language"], "en-US")
        self.assertEqual(headers["Host"], "api.kingdomsatwar.com:443")
        self.assertEqual(headers["Connection"], "Keep-Alive")

    def test_headers_auth_general(self):
        headers = self.user.get_headers_auth()
        self.assertEqual(
            headers["Content-Type"], "application/x-www-form-urlencoded;charset=utf-8"
        )
        self.assertEqual(headers["Accept"], "application/json")
        self.assertEqual(headers["Accept-Encoding"], "gzip")
        self.assertEqual(headers["Accept-Language"], "en-US")
        self.assertEqual(headers["Host"], "api.kingdomsatwar.com:443")
        self.assertEqual(headers["Connection"], "Keep-Alive")

    @patch("kaw.parser.parser.parse")
    def test_update(self, mock):
        user = User(**self.user_attributes)
        updated_data = {
            "access_token": "updated_access_token",
            "refresh_token": "updated_refresh_token",
            "username": "updated_username",
        }
        mock.return_value = updated_data
        user.update(None)
        self.assertEqual(user.data.access_token, "updated_access_token")
        self.assertEqual(user.data.refresh_token, "updated_refresh_token")
        self.assertEqual(user.data.username, "updated_username")

    def test_poll(self):
        # TODO
        pass

    @patch.object(Request, "post")
    def test_login(self, mock):
        """This test is likely inconclusive and needs to be compared against a real login() request."""
        if DISABLE_2FA:
            with self.assertRaises(NotImplementedError):
                self.test_account.login()
            return

        try:
            self.test_account.login()
        except ValidationError:
            pass

        expected_parameters = {
            "url": "/game/login/oauth/",
            "proxy": "http://dqtonyta:l9newfx70e7r@45.170.13.131:8157/",
            "headers": {
                "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "Accept-Language": "en-US",
                "user-agent": "kawdroid/326",
                "Host": "api.kingdomsatwar.com:443",
                "Connection": "Keep-Alive",
            },
            "grant_type": "password",
            "username": "teansrisotto1@verizonmail.ca",
            "password": "R*8J%?0np40)",
            "channel_id": 16,
            "client_id": "ata.squid.kaw",
            "bundle_id": "ata.squid.kaw",
            "client_version": 326,
            "scope": '["all"]',
            "version": 186915,
            "client_secret": "n0ts0s3cr3t",
            "device_id": "e5055486-b841-4069-b897-b7207e472616",
            "client_information": json.dumps(
                {
                    "af_id": "6781855665478-1266283465124447660",
                    "android_advertising": "a8a30292-6c87-4011-a7e0-a7df88871402",
                    "android_id": "eb4eb14553bcf8d2",
                    "app_set_id": "e5055486-b841-4069-b897-b7207e472616",
                    "bundle_id": "ata.squid.kaw",
                    "country": "CA",
                    "dpi": "xhdpi",
                    "ether_map": {"1": "0E:1E:96:91:9C:B0"},
                    "hardware_version": "Android|SM-A405FN",
                    "language": "en",
                    "limit_ad_tracking": False,
                    "locale": "en_CA",
                    "os_build": "Build/SP1A.210812.016",
                    "os_name": "Android",
                    "os_version": "12",
                    "referrer": "utm_source=google-play&utm_medium=organic",
                    "screen_size": "screen_large",
                    "user_agent": "Mozilla/5.0 (Linux; Android 12; SM-A405FN Build/SP1A.210812.016; wv) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/4.0 Chrome/103.0.5060.53.6 Mobile Safari/604.1",
                    "version_name": "4.73",
                }
            ),
        }
        positional_args, kw_args = self.mock.call_args
        self.maxDiff = None
        self.assertEqual(kw_args, expected_parameters)

    def test_refresh(self):
        # TODO: Mock the session instead and check args to "send"
        try:
            self.test_account.refresh()
        except ValidationError:
            pass

        mock_model = RequestModel(
            proxy="http://dqtonyta:l9newfx70e7r@45.170.13.131:8157/",
            url="/game/login/oauth/",
            headers=HeadersModel(
                **{
                    "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
                    "Accept": "application/json",
                    "Accept-Encoding": "gzip",
                    "Accept-Language": "en-US",
                    "user-agent": "kawdroid/326",
                    "Host": "api.kingdomsatwar.com:443",
                    "Connection": "Keep-Alive",
                }
            ),
        )

        expected_parameters = {
            "model": mock_model,
            "channel_id": 16,
            "client_id": "ata.squid.kaw",
            "client_version": 326,
            "refresh_token": "RKIcWFjtCKfO0+wWMjbEVwuWDdFm7CRiLvyoTitWMyYZNsXMLqUxTQ69cpNGMYUdu8a55Q0bQYzW6Mo3ybUP7g==",
            "scope": '["all"]',
            "version": 186915,
            "client_secret": "n0ts0s3cr3t",
            "grant_type": "refresh_token",
            "last_asset_invalidation_id_received": "-1",
            "client_information": json.dumps(
                {
                    "android_advertising": "a8a30292-6c87-4011-a7e0-a7df88871402",
                    "android_id": "eb4eb14553bcf8d2",
                    "app_set_id": "e5055486-b841-4069-b897-b7207e472616",
                    "bundle_id": "ata.squid.kaw",
                    "country": "CA",
                    "dpi": "xhdpi",
                    "ether_map": {"1": "0E:1E:96:91:9C:B0"},
                    "hardware_version": "Android|SM-A405FN",
                    "language": "en",
                    "limit_ad_tracking": False,
                    "locale": "en_CA",
                    "os_build": "Build/SP1A.210812.016",
                    "os_name": "Android",
                    "os_version": "12",
                    "referrer": "utm_source=google-play&utm_medium=organic",
                    "screen_size": "screen_large",
                    "user_agent": "Mozilla/5.0 (Linux; Android 12; SM-A405FN Build/SP1A.210812.016; wv) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/4.0 Chrome/103.0.5060.53.6 Mobile Safari/604.1",
                    "version_name": "4.73",
                }
            ),
        }
        positional_args, kw_args = self.mock.call_args
        self.maxDiff = None
        self.assertFalse(positional_args)
        self.assertEqual(kw_args, expected_parameters)

    def test_get_profile(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_profile(profile_user_id=12345)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        req.headers.pop("Content-Length", None)

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/user/get_profile/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"profile_user_id": ["12345"]}
        self.assertEqual(actual, expected)

    def test_get_own_profile(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_own_profile()

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/user/get_own_profile/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        self.assertEqual(req.body, None)

    def test_get_profile_by_username(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_profile_by_username(profile_username="Wall")

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/user/get_profile_by_username/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"profile_username": ["Wall"]}  # parse_qs makes lists.
        self.assertEqual(actual, expected)

    def test_get_active_user_quests(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_active_user_quests()

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/quest/get_active_user_quests/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        self.assertEqual(req.body, None)

    def test_set_status_message(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.set_status_message(message="My banner message.")

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/user/set_status_message/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"message": ["My banner message."]}
        self.assertEqual(actual, expected)

    def test_get_allies(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_allies(profile_user_id=67890)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(req.url, "https://api.kingdomsatwar.com/game/user/get_clan/")
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"profile_user_id": ["67890"]}
        self.assertEqual(actual, expected)

    def test_get_user_achievements(self):
        """Test case automatically generated from the API schema definition."""
        pass

    def test_search_clan_members_by_cost(self):
        """Test case automatically generated from the API schema definition."""
        pass

    def test_buy_clan_member(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.purchase_ally(ally_id=98765)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/purchase/buy_clan_member/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"clan_member_id": ["98765"]}
        self.assertEqual(actual, expected)

    def test_drop_clan_member(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.drop_ally(ally_id=98765)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/purchase/drop_clan_member/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"clan_member_id": ["98765"]}
        self.assertEqual(actual, expected)

    def test_get_drop_clan_member_refund(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_ally_drop_value(ally_id=98765)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url,
            "https://api.kingdomsatwar.com/game/purchase/get_drop_clan_member_refund/",
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"clan_member_id": ["98765"]}
        self.assertEqual(actual, expected)

    def test_attack(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.attack(target_id=55555)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(req.url, "https://api.kingdomsatwar.com/game/fight/attack/")
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"defender_id": ["55555"]}
        self.assertEqual(actual, expected)

    def test_steal(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.steal(target_id=55555)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/fight/espionage/steal/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"defender_id": ["55555"]}
        self.assertEqual(actual, expected)

    def test_assassinate(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.assassinate(target_id=55555)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/fight/espionage/assassinate/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"defender_id": ["55555"]}
        self.assertEqual(actual, expected)

    def test_scout(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.scout(target_id=55555)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/fight/espionage/scout/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"defender_id": ["55555"]}
        self.assertEqual(actual, expected)

    def test_get_fight_list(self):
        """Test case automatically generated from the API schema definition."""
        pass

    def test_attack_epic_battle(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.attack_epic_battle(
                instance_id=123,
            )

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/group/mission/instance/attack/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {
            "instance_id": ["123"],
            "equipped_item_id": ["1", "2", "3"],
            "target": ["1"],
            "stage": ["1"],
            "graceful_no_effect": ["false"],
        }
        self.assertEqual(actual, expected)

    def test_assassinate_epic_battle(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.assassinate_epic_battle(
                instance_id=123,
            )

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url,
            "https://api.kingdomsatwar.com/game/group/mission/instance/assassinate/",
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {
            "instance_id": ["123"],
            "equipped_item_id": ["1", "2", "3"],
            "target": ["1"],
            "stage": ["1"],
            "graceful_no_effect": ["false"],
        }
        self.assertEqual(actual, expected)

    def test_steal_epic_battle(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.steal_epic_battle(
                instance_id=123,
            )

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/group/mission/instance/steal/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {
            "instance_id": ["123"],
            "equipped_item_id": ["1", "2", "3"],
            "target": ["1"],
            "stage": ["1"],
            "graceful_no_effect": ["false"],
        }
        self.assertEqual(actual, expected)

    def test_scout_epic_battle(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.scout_epic_battle(
                instance_id=123,
            )

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/group/mission/instance/scout/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {
            "instance_id": ["123"],
            "equipped_item_id": ["1", "2", "3"],
            "target": ["1"],
            "stage": ["1"],
            "graceful_no_effect": ["false"],
        }
        self.assertEqual(actual, expected)

    def test_item_epic_battle(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.item_epic_battle(
                item_id=111,
                instance_id=123,
            )

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url,
            "https://api.kingdomsatwar.com/game/group/mission/instance/item_action/",
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {
            "item_id": ["111"],
            "instance_id": ["123"],
            "equipped_item_id": ["1", "2", "3"],
            "target": ["1"],
            "stage": ["1"],
            "graceful_no_effect": ["false"],
        }
        self.assertEqual(actual, expected)

    def test_sell_building(self):
        """Test case automatically generated from the API schema definition."""
        mock = Mock()

        with suppress(ValidationError):
            self.user.sell_building(world=1, location=100, manager=mock)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/purchase/raze_building/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"world": ["1"], "location": ["100"]}
        self.assertEqual(actual, expected)

        mock.event.assert_called()

    def test_upgrade_building(self):
        """Test case automatically generated from the API schema definition."""
        mock = Mock()

        with suppress(ValidationError):
            self.user.upgrade_building(
                world=1, location=100, level=2, use_token="false", manager=mock
            )

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/purchase/upgrade_building/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {
            "world": ["1"],
            "location": ["100"],
            "level": ["2"],
            "use_token": ["false"],
        }
        self.assertEqual(actual, expected)

        mock.event.assert_called()

    def test_purchase_building(self):
        """Test case automatically generated from the API schema definition."""
        mock = Mock()

        with suppress(ValidationError):
            self.user.purchase_building(
                world=1, location=100, building_id=300, use_token="false", manager=mock
            )

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/purchase/buy_building/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {
            "world": ["1"],
            "location": ["100"],
            "building_id": ["300"],
            "use_token": ["false"],
        }
        self.assertEqual(actual, expected)

        mock.event.assert_called()

    def test_purchase_land(self):
        """Test case automatically generated from the API schema definition."""
        mock = Mock()

        with suppress(ValidationError):
            self.user.purchase_land(world=1, location=100, manager=mock)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/purchase/buy_land/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"world": ["1"], "location": ["100"]}
        self.assertEqual(actual, expected)

        mock.event.assert_called()

    def test_get_mission(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_mission(guild_id=12345)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/group/mission/get_mission/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"group_id": ["12345"]}
        self.assertEqual(actual, expected)

    def test_get_target(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_target(instance_id=54321)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url,
            "https://api.kingdomsatwar.com/game/group/mission/instance/get_target/",
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {
            "instance_id": ["54321"],
            "target": ["1"],
            "stage": ["1"],
            "include_initialization_info": ["true"],
        }
        self.assertEqual(actual, expected)

    def test_get_guild(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_guild(guild_id=789)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(req.url, "https://api.kingdomsatwar.com/game/guild/get_guild/")
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"guild_id": ["789"]}
        self.assertEqual(actual, expected)

    def test_get_event_progress(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_event_progress(event_id=456)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/event/get_progress/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"event_id": ["456"]}
        self.assertEqual(actual, expected)

    def test_request_join_clan(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.request_join_clan(guild_id=789, return_profile="true")

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/guild/request_join/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"guild_id": ["789"], "return_profile": ["true"]}
        self.assertEqual(actual, expected)

    def test_get_user_quest_history(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_user_quest_history()

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/quest/get_user_quest_history/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        self.assertEqual(req.body, None)  # No body expected

    def test_get_user_quest_task_states(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.get_user_quest_task_states(
                receive_group_announcement_enabled="false"
            )

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url,
            "https://api.kingdomsatwar.com/game/quest/get_user_quest_task_states/",
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"receive_group_announcement_enabled": ["false"]}
        self.assertEqual(actual, expected)

    def test_start_questline(self):
        """Test case automatically generated from the API schema definition."""
        with suppress(ValidationError):
            self.user.start_questline(questline_id=654)

        _, kw = self.user_mock.call_args
        req = kw["request"]
        del req.headers["Content-Length"]

        self.assertEqual(
            req.url, "https://api.kingdomsatwar.com/game/quest/start_questline/"
        )
        self.assertEqual(req.headers, self.auth_headers)
        self.assertEqual(req.method, "POST")

        actual = urllib.parse.parse_qs(req.body)
        expected = {"questline_id": ["654"]}
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
