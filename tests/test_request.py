# ruff: noqa

import os
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests

from kaw.exceptions import InvalidProxyFormatError
from kaw.models import RequestModel, AuthenticatedRequestModel, HeadersModel
from kaw.request import Request
from kaw.schema import Schema

from pydantic import ValidationError

EXAMPLE_SCHEMA = os.path.join(Path(__file__).parent, "example_openapi_schema.yaml")


def get_headers():
    headers = {
        "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "Accept-Language": "en-US",
        "user-agent": "kawdroid/327",
        "Host": "api.kingdomsatwar.com:443",
        "Connection": "Keep-Alive",
    }
    return headers


class TestRequest(unittest.TestCase):
    @patch("kaw.request.requests.post")
    def test_request_raises_with_no_headers(self, mock: MagicMock):
        request = Request(Schema(EXAMPLE_SCHEMA).get_url(), requests.Session())
        with self.assertRaises(ValidationError):
            print(request.post)
            request.post(
                RequestModel(
                    proxy="http://dqtonyta:l9newfx70e7r@206.206.64.15:5976/",
                    url="/game/x/y/",
                    headers=None,
                ),
                **{"a": 1},
            )

    @patch("kaw.request.requests.post")
    def test_request_raises_with_empty_headers(self, mock: MagicMock):
        request = Request(Schema(EXAMPLE_SCHEMA).get_url(), requests.Session())
        with self.assertRaises(ValidationError):
            request.post(
                RequestModel(
                    proxy="http://dqtonyta:l9newfx70e7r@206.206.64.15:5976/",
                    url="/game/x/y/",
                    headers=HeadersModel(**{}),
                ),
                **{"a": 1},
            )

    @patch("kaw.request.requests.post")
    def test_request_raises_with_invalid_proxy(self, mock: MagicMock):
        headers = get_headers()
        request = Request(Schema(EXAMPLE_SCHEMA).get_url(), requests.Session())
        with self.assertRaises(ValidationError):
            request.post(
                RequestModel(
                    proxy="x x", url="/game/", headers=HeadersModel(**get_headers())
                ),
                **{"a": 1},
            )
