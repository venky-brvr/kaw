"""Simple request wrapper."""

import logging
from enum import Enum
from typing import Any, Dict, Mapping, TypedDict, Union, cast

import requests

from .config import settings
from .exceptions import MISSING_HEADERS_ERROR_MSG, FailureError
from .models import AuthenticatedRequestModel, RequestModel
from .structs import JSONType

logger = logging.getLogger(__name__)


VALID_PROXY_RE = r"^(https?)://([\w-]+):([\w-]+)@([\w.-]+):(\d+)/?$"


# Standard headers for pre-auth requests.
# Content-Length is automatically populated by requests, see:
# https://requests.readthedocs.io/en/latest/user/quickstart/#custom-headers
Headers = TypedDict(
    "Headers",
    {
        "Content-Type": str,
        "Accept": str,
        "Accept-Encoding": str,
        "Accept-Language": str,
        "user-agent": str,
        "Host": str,
        "Connection": str,
    },
)


class AuthHeaders(Headers):
    """Headers for requests that require authentication."""

    Authorization: str


class HTTPRequestMethod(str, Enum):
    """HTTP Request Methods."""

    POST = "POST"
    GET = "GET"


class Request:
    """HTTP request handler.

    Attributes:
        base_url: The base API URL.
        session: The requests session object.
    """

    def __init__(self, base_url: str, session: requests.Session) -> None:
        """Initialize the class.

        Args:
            base_url: The base URL of the API to serve requests to.
            session: The requests session object.
        """
        self.base_url = base_url
        self.session = session

    def prepare(
        self,
        method: HTTPRequestMethod,
        url: str,
        headers: Dict[str, Any],
        **kwargs: JSONType,
    ) -> requests.PreparedRequest:
        """Perform validation and prepare the request.

        Args:
            method: ...
            url: ...
            headers: ...
            kwargs: ...

        Returns:
            PreparedRequest: The prepared request object.
        """
        # Perform the neccessary validation.
        if not headers:
            raise AttributeError(MISSING_HEADERS_ERROR_MSG)

        request_headers = cast(Mapping[str, str], headers)

        # Prepare the request.
        request = requests.Request(
            method=method.value,
            url=url,
            headers=request_headers,
            data=kwargs,
        )
        prepared_request = request.prepare()
        return prepared_request

    def post(
        self,
        model: Union[RequestModel, AuthenticatedRequestModel],
        **kwargs: JSONType,
    ) -> JSONType:
        """Send a POST request.

        Submits a POST request to the endpoint specified in `url` where `proxy`
        is the HTTP proxy given in the format:

        http://dqtonyta:l9newfx70e7r@45.170.13.131:8157/

        And the `url` is the endpoint to be appended to the base URL.

        Kwargs is expected to contain the contents of the request body.

        Args:
            model: The request data model.
            kwargs: The request body.

        Raises:
            InvalidProxyFormatError: The provided proxy is an invalid format.

        Returns:
            dict: JSON response.
        """
        url = self.base_url + model.url

        prepared_request = self.prepare(
            method=HTTPRequestMethod.POST,
            url=url,
            headers=model.headers_dump(),
            **kwargs,
        )

        if settings.config.config.require_proxy and not model.proxy:
            raise ValueError("Proxies are required but no proxy was provided.")

        https_proxy = {"https": model.proxy} if model.proxy else None

        try:
            r = self.session.send(
                request=prepared_request,
                proxies=https_proxy,
                timeout=settings.config.config.request_timeout,
            )
            try:
                if "exception" in r.json():
                    raise FailureError(r.json()["exception"])
            except requests.exceptions.JSONDecodeError:
                pass
            # Some responses are integers.
            except TypeError:
                pass
        except requests.exceptions.ProxyError:
            raise
        except requests.exceptions.SSLError:
            raise
        # Proxy and SSL Errors are subclasses of ConnectionError, so handle this last.
        except requests.exceptions.ConnectionError:
            raise
        except requests.exceptions.Timeout:
            logger.exception("Request Timed Out - %s", url)
            raise
        else:
            return cast(Dict[str, Any], r.json())
