"""Settings, read from a .env file or environment variables."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


@dataclass(frozen=True)
class Settings:
    server_url: str = _env("APPIUM_SERVER_URL", "http://127.0.0.1:4723")
    default_wait: int = int(_env("DEFAULT_WAIT", "15"))

    android_udid: str = _env("ANDROID_UDID")
    android_app_package: str = _env("ANDROID_APP_PACKAGE", "com.android.settings")
    android_app_activity: str = _env("ANDROID_APP_ACTIVITY", ".Settings")

    ios_udid: str = _env("IOS_UDID")
    ios_platform_version: str = _env("IOS_PLATFORM_VERSION")
    ios_bundle_id: str = _env("IOS_BUNDLE_ID", "com.apple.Preferences")
    ios_team_id: str = _env("IOS_TEAM_ID")
    ios_signing_id: str = _env("IOS_SIGNING_ID", "Apple Development")


settings = Settings()
