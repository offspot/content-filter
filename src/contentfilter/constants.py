import logging
import os
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger("cf")
yesno = ("Y", "1", "yes", "on")


class EndpointFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return (
            record.args  # type: ignore
            and len(record.args) >= 3  # noqa: PLR2004
            and record.args[2] != "/healthz"  # type: ignore
        )


logging.getLogger("uvicorn.access").addFilter(EndpointFilter())


class ReverseProxyType(Enum):
    CADDY_LIVE = "caddy_live"
    CADDY_JSON = "caddy_json"
    CADDYFILE = "caddyfile"
    NGINX = "nginx"


@dataclass
class Conf:
    src_root: Path = Path(__file__).parent
    assets_path: Path = Path(
        os.getenv("ASSETS_PATH", "") or Path(__file__).parent.joinpath("assets")
    )
    database_path: Path = Path(os.getenv("DATABASE_PATH", "urls.json"))
    webroot_prefix: str = os.getenv("WEBROOT_PREFIX", "").strip()
    reverse_proxy_type: ReverseProxyType = getattr(  # noqa: RUF009
        ReverseProxyType, os.getenv("REVERSE_PROXY", "caddyfile").upper()
    )
    filter_respects_scheme: bool = (
        os.getenv("FILTER_RESPECTS_SCHEME", "").upper() in yesno
    )
    filter_respects_host: bool = os.getenv("FILTER_RESPECTS_HOST", "").upper() in yesno
    filter_kiwix_tweak_domain: str = os.getenv("FILTER_KIWIX_TWEAK_DOMAIN", "").lower()
    filter_protected_hosts: tuple[str, ...] = tuple(
        os.getenv("FILTER_PROTECTED_HOSTS", "").split(",")
    )
    caddy_api_endpoint: str | None = os.getenv("CADDY_ADMIN_URL", "").strip() or None
    caddy_server_name: str | None = os.getenv("CADDY_SERVER_NAME", "").strip()
    allowed_origins = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost|http://localhost:8000|http://localhost:8080",  # dev fallback
    ).split("|")
    auth_secret: str = os.getenv("AUTH_SECRET", os.urandom(24).hex())
    admin_password: str = os.getenv("ADMIN_PASSWORD", os.urandom(4).hex())
    caddy_timeout: int = 20
    supported_locales: tuple[str, ...] = ("en", "fr")
    default_locale: str = os.getenv("DEFAULT_LOCALE", "en").lower()

    # changed by middleware
    locales_dir: Path = Path(__file__).parent.joinpath("locales")
    current_locale: str = os.getenv("DEFAULT_LOCALE", "en").lower()
