import os
import socket

import pytest

import urllib3.util.connection

from evs import ApiClient, Configuration


def _use_ipv4() -> socket.AddressFamily:
    return socket.AF_INET


# skip ipv6 and force ipv4
urllib3.util.connection.allowed_gai_family = _use_ipv4


DEFAULT_API_URL = "https://api-evsrest.nci.nih.gov/api/v1"


def base_url() -> str:
    """
    The base URL for the client: API_URL (the same variable the curl and bash examples use,
    e.g. https://api-evsrest.nci.nih.gov/api/v1) or production when it is not set, without a
    trailing "/" or "/api/v1" (the client adds "/api/v1" to each request path itself).
    """
    url = (os.environ.get("API_URL") or DEFAULT_API_URL).strip().rstrip("/")
    return url[: -len("/api/v1")] if url.endswith("/api/v1") else url


@pytest.fixture(scope="session")
def api_client() -> ApiClient:
    """
    An ApiClient pointed at base_url()
    """
    return ApiClient(Configuration(host=base_url()))
