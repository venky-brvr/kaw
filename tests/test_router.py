# ruff: noqa
from typing import Any
import requests
import unittest
from unittest.mock import Mock, MagicMock, patch
from os.path import dirname, join

from kaw.router import Router
from kaw.exceptions import FunctionCallValidationError
from kaw.request import Request
from kaw.session import OAuthSession
from kaw.schema import Schema

from pydantic import ValidationError

context_file = join(dirname(__file__), "example.auth.context.yaml")


class TestRouter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()

    def setUp(self):
        mock = Mock(return_value=6)
        requests.post = mock

        class MockSession(OAuthSession):
            def __init__(self) -> None:
                self.proxy = "http://xyasda:122143@123.456.77:53"
                self.access_token = "access_token"

            def get_access_token(self) -> str | None:
                return self.access_token

            def get_email(self) -> str:
                return "email@gmail.com"

            def get_password(self) -> str:
                return "password123"

            def get_proxy(self) -> str:
                return self.proxy

            def get_refresh_token(self) -> str | None:
                return "refresh_token"

            def get_headers(self) -> Any:
                return {
                    "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
                    "Accept": "application/json",
                    "Accept-Encoding": "gzip",
                    "Accept-Language": "en-US",
                    "user-agent": "kawdroid/xyz",
                    "Host": "api.kingdomsatwar.com:443",
                    "Connection": "Keep-Alive",
                }

            def get_headers_auth(self) -> Any:
                h = self.get_headers()
                h["Authorization"] = "Bearer xyz"
                return h

        self.session = MockSession()

    @patch("kaw.request.Request.post")
    def test_post_is_mocked(self, mock):
        router = Router(self.session)
        s = Schema("./kaw/openapi/openapi.yaml")
        r = Request(s, requests.Session())
        assert requests.post() == 6
        print(requests.post())

    @patch("kaw.request.Request.post")
    def test_register_uses_library_request_class(self, mock):
        router = Router(self.session)
        self.assertEqual(router.get_profile_by_username.f, Request.post)

    @patch("kaw.request.Request.post")
    def test_register_creates_attributes(self, mock):
        router = Router(self.session)
        self.assertTrue(hasattr(router, "search_allies"))
        self.assertTrue(hasattr(router, "login"))
        self.assertTrue(hasattr(router, "get_profile"))

    @patch("kaw.request.Request.post")
    def test_register_uses_correct_url(self, mock):
        router = Router(self.session)
        val = "/game/user/search_clan_members_by_cost/"
        self.assertEqual(router.search_allies.deferred().url, val)
        val = "/game/login/oauth/"
        self.assertEqual(router.login.deferred().url, val)
        val = "/game/user/get_profile/"
        self.assertEqual(router.get_profile.deferred().url, val)

    @patch("kaw.request.Request.post")
    def test_request_body_successful_validation(self, mock):
        router = Router(self.session)
        mock = Mock()
        router.search_allies.deferred = mock
        router.search_allies(
            min_cost=5,
            max_cost=10,
            offset=20,
            limit=20,
        )
        # Shouldn't raise.
        mock.assert_called()

    @patch("kaw.request.Request.post")
    def test_request_body_validation_raises_on_extra_arg(self, mock: MagicMock):
        router = Router(self.session)
        with self.assertRaises(FunctionCallValidationError):
            router.search_allies(
                min_cost=5,
                max_cost=10,
                offset=20,
                limit=20,
                random=6,
            )

    @patch("kaw.request.Request.post")
    def test_request_body_validation_raises_on_missing_required_arg(self, mock):
        router = Router(self.session)
        with self.assertRaises(FunctionCallValidationError):
            # 'limit' is a required argument for 'search_allies',
            # so this should raise.
            router.search_allies(
                min_cost=5,
                max_cost=10,
                offset=20,
            )

    @patch("kaw.request.Request.post")
    def test_request_body_validation_does_not_allow_external_headers(self, mock):
        router = Router(self.session)
        with self.assertRaises(FunctionCallValidationError):
            router.search_allies(
                headers={"foo": "bar"},
                limit=5,
                min_cost=5,
                max_cost=10,
                offset=20,
            )

    @patch("kaw.request.Request.post")
    def test_request_body_validation_does_not_allow_external_proxy(self, mock):
        router = Router(self.session)
        with self.assertRaises(FunctionCallValidationError):
            router.search_allies(
                proxy="xyz",
                limit=5,
                min_cost=5,
                max_cost=10,
                offset=20,
            )

    @patch("kaw.request.Request.post")
    def test_request_body_validation_raises_on_wrong_type(self, mock):
        router = Router(self.session)
        with self.assertRaises(FunctionCallValidationError):
            router.search_allies(
                min_cost=5,
                max_cost=10,
                offset=20,
                limit="wrong_type",
            )

    @patch("kaw.request.Request.post")
    def test_raises_on_no_kwargs(self, mock):
        router = Router(self.session)
        with self.assertRaises(FunctionCallValidationError):
            router.search_allies()

    @patch("kaw.request.Request.post")
    def test_raises_on_missing_headers(self, mock):
        router = Router(self.session)
        # TODO: Set session headers = None
        router.session.get_headers = lambda: {}
        with self.assertRaises(ValidationError):
            router.search_allies(
                min_cost=5,
                max_cost=10,
                offset=20,
                limit=20,
            )

    @patch("kaw.request.Request.post")
    def test_missing_proxy_connects_directly(self, mock):
        router = Router(self.session)
        router.session.get_proxy = lambda: None
        router.search_allies(
            min_cost=5,
            max_cost=10,
            offset=20,
            limit=20,
        )
        mock.assert_called_once()
        model = mock.call_args.kwargs.get("model") or mock.call_args.args[0]
        self.assertIsNone(model.proxy)

    @patch("kaw.request.Request.post")
    def test_wrong_type_optional_field(self, mock):
        router = Router(self.session)
        with self.assertRaises(FunctionCallValidationError):
            router.search_allies(
                min_cost=5,
                max_cost=10,
                limit=5,
                offset="wrong_type_optional",
            )

    @patch("kaw.request.Request.post")
    def test_missing_optional_field_does_not_raise(self, mock):
        router = Router(self.session)
        router.search_allies(
            min_cost=5,
            max_cost=10,
            limit=5,
        )
        # Should not raise.


if __name__ == "__main__":
    unittest.main()
