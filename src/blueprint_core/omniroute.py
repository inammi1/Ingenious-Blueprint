import json
import os
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class OmniRouteError(RuntimeError):
    """Base error for the optional local OmniRoute integration."""


class OmniRouteDisabled(OmniRouteError):
    """Raised when project routing has not been explicitly enabled."""


@dataclass(frozen=True)
class OmniRouteConfig:
    enabled: bool = False
    allow_content: bool = False
    base_url: str = "http://127.0.0.1:20128/v1"
    model: str = "auto"
    api_key: str = ""
    timeout_seconds: float = 120.0

    @classmethod
    def from_environment(cls) -> "OmniRouteConfig":
        return cls(
            enabled=_env_flag("BLUEPRINT_OMNIROUTE_ENABLED"),
            allow_content=_env_flag("BLUEPRINT_OMNIROUTE_ALLOW_CONTENT"),
            base_url=os.getenv(
                "BLUEPRINT_OMNIROUTE_BASE_URL", "http://127.0.0.1:20128/v1"
            ).rstrip("/"),
            model=os.getenv("BLUEPRINT_OMNIROUTE_MODEL", "auto"),
            api_key=os.getenv("BLUEPRINT_OMNIROUTE_API_KEY", ""),
            timeout_seconds=float(os.getenv("BLUEPRINT_OMNIROUTE_TIMEOUT", "120")),
        )


class OmniRouteClient:
    def __init__(self, config: OmniRouteConfig | None = None):
        self.config = config or OmniRouteConfig.from_environment()
        self._validate_endpoint()

    def complete(self, prompt: str, *, model: str | None = None) -> str:
        if not self.config.enabled:
            raise OmniRouteDisabled(
                "OmniRoute is disabled. Set BLUEPRINT_OMNIROUTE_ENABLED=1 to enable it."
            )
        if not self.config.allow_content:
            raise OmniRouteDisabled(
                "Content forwarding is disabled. Set "
                "BLUEPRINT_OMNIROUTE_ALLOW_CONTENT=1 only for approved prompts."
            )

        payload = {
            "model": model or self.config.model,
            "messages": [{"role": "user", "content": prompt}],
        }
        headers = {"Content-Type": "application/json"}
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key}"

        request = Request(
            f"{self.config.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.config.timeout_seconds) as response:
                body = json.loads(response.read())
        except (HTTPError, URLError, TimeoutError) as error:
            raise OmniRouteError(f"OmniRoute request failed: {error}") from error

        try:
            return body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise OmniRouteError("OmniRoute returned an invalid chat response") from error

    def _validate_endpoint(self) -> None:
        parsed = urlparse(self.config.base_url)
        if parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost"}:
            raise OmniRouteError(
                "The project client only permits a local HTTP OmniRoute endpoint."
            )


def _env_flag(name: str) -> bool:
    return os.getenv(name, "").strip().lower() in {"1", "true", "yes", "on"}
