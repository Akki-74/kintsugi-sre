import pytest

from backend.main import browser_origin_allowed


@pytest.mark.parametrize(
    ("origin", "scheme", "host", "allowed"),
    [
        (None, "http", "localhost:8000", True),
        ("http://localhost:5143", "ws", "localhost:5143", True),
        ("https://dashboard.example", "wss", "dashboard.example", True),
        ("http://dashboard.example", "https", "dashboard.example", False),
        ("https://other.example", "wss", "dashboard.example", False),
        ("null", "http", "localhost:8000", False),
    ],
)
def test_browser_origin_policy(origin, scheme, host, allowed):
    assert browser_origin_allowed(origin, scheme, host) is allowed
