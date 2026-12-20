"""Starts an Appium session for each test and closes it afterwards.

Choose the platform with:  pytest --platform android   (or ios)
"""

from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions

from config import settings

ARTIFACTS = Path(__file__).parent / "artifacts"


def pytest_addoption(parser):
    parser.addoption(
        "--platform",
        action="store",
        default="android",
        choices=["android", "ios"],
        help="Which platform to run on (default: android)",
    )


@pytest.fixture(scope="session")
def platform(request) -> str:
    return request.config.getoption("--platform")


def pytest_collection_modifyitems(config, items):
    """Skip tests marked for the other platform."""
    chosen = config.getoption("--platform")
    other = "ios" if chosen == "android" else "android"
    skip = pytest.mark.skip(reason=f"only runs on {other}")
    for item in items:
        if other in item.keywords and chosen not in item.keywords:
            item.add_marker(skip)


def android_options() -> UiAutomator2Options:
    opts = UiAutomator2Options()
    opts.platform_name = "Android"
    opts.automation_name = "UiAutomator2"
    opts.app_package = settings.android_app_package
    opts.app_activity = settings.android_app_activity
    opts.no_reset = True  # the app is already installed; keep its data
    opts.new_command_timeout = 120
    if settings.android_udid:
        opts.udid = settings.android_udid
    return opts


def ios_options() -> XCUITestOptions:
    opts = XCUITestOptions()
    opts.platform_name = "iOS"
    opts.automation_name = "XCUITest"
    opts.bundle_id = settings.ios_bundle_id
    opts.no_reset = True  # the app is already installed; keep its data
    opts.new_command_timeout = 120
    if settings.ios_udid:
        opts.udid = settings.ios_udid
    if settings.ios_platform_version:
        opts.platform_version = settings.ios_platform_version
    if settings.ios_team_id:
        # Signs WebDriverAgent so it can run on a real device
        opts.set_capability("appium:xcodeOrgId", settings.ios_team_id)
        opts.set_capability("appium:xcodeSigningId", settings.ios_signing_id)
        opts.set_capability("appium:updatedWDABundleId",
                            f"{settings.ios_team_id}.WebDriverAgentRunner")
    return opts


@pytest.fixture
def driver(platform):
    options = android_options() if platform == "android" else ios_options()
    drv = webdriver.Remote(settings.server_url, options=options)
    drv.implicitly_wait(0)  # we use explicit waits in BasePage
    yield drv
    drv.quit()


@pytest.fixture
def app_id(platform) -> str:
    return (settings.android_app_package if platform == "android"
            else settings.ios_bundle_id)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Save a screenshot when a test fails."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv is not None:
            ARTIFACTS.mkdir(exist_ok=True)
            path = ARTIFACTS / f"FAILED_{item.name}.png"
            try:
                drv.save_screenshot(str(path))
                print(f"\nScreenshot saved: {path}")
            except Exception as exc:  # session may already be gone
                print(f"\nCould not save screenshot: {exc}")
