import json

import pytest

from blueprint_core.omniroute import OmniRouteClient, OmniRouteConfig, OmniRouteDisabled


def test_config_defaults_to_disabled_local_gateway(monkeypatch):
    monkeypatch.delenv("BLUEPRINT_OMNIROUTE_ENABLED", raising=False)
    monkeypatch.delenv("BLUEPRINT_OMNIROUTE_BASE_URL", raising=False)

    config = OmniRouteConfig.from_environment()

    assert config.enabled is False
    assert config.base_url == "http://127.0.0.1:20128/v1"
    assert config.model == "auto"


def test_client_rejects_requests_until_explicitly_enabled(monkeypatch):
    monkeypatch.delenv("BLUEPRINT_OMNIROUTE_ENABLED", raising=False)

    with pytest.raises(OmniRouteDisabled):
        OmniRouteClient().complete("Return one word.")


def test_client_posts_openai_compatible_payload(monkeypatch):
    monkeypatch.setenv("BLUEPRINT_OMNIROUTE_ENABLED", "1")
    monkeypatch.setenv("BLUEPRINT_OMNIROUTE_ALLOW_CONTENT", "1")
    captured = {}

    def fake_request(request, timeout):
        captured["url"] = request.full_url
        captured["body"] = json.loads(request.data)
        return _Response(json.dumps({"choices": [{"message": {"content": "done"}}]}))

    monkeypatch.setattr("blueprint_core.omniroute.urlopen", fake_request)

    result = OmniRouteClient().complete("Return one word.", model="auto/coding")

    assert result == "done"
    assert captured["url"] == "http://127.0.0.1:20128/v1/chat/completions"
    assert captured["body"] == {
        "model": "auto/coding",
        "messages": [{"role": "user", "content": "Return one word."}],
    }


class _Response:
    def __init__(self, body: str):
        self.body = body

    def read(self) -> bytes:
        return self.body.encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None
