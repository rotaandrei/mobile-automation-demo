"""Smoke tests: work on any app, including the default Settings app."""

from appium.webdriver.applicationstate import ApplicationState

from pages.base_page import BasePage


def test_app_launches_in_foreground(driver, app_id):
    driver.activate_app(app_id)
    state = driver.query_app_state(app_id)
    assert state == ApplicationState.RUNNING_IN_FOREGROUND, (
        f"{app_id} is not in the foreground (state={state})")


def test_capture_screen_and_elements(driver, app_id, platform):
    """Saves a screenshot and the element tree, so you can find ids to use."""
    page = BasePage(driver)
    driver.activate_app(app_id)

    shot = page.screenshot(f"{platform}_home")
    source = page.save_page_source(f"{platform}_home")

    assert shot.stat().st_size > 0
    assert "<" in source.read_text(encoding="utf-8")


def test_scroll_and_come_back(driver, app_id):
    page = BasePage(driver)
    driver.activate_app(app_id)

    before = driver.page_source
    page.swipe_up()
    page.swipe_down()

    # The app should still be open and responsive after scrolling
    assert driver.query_app_state(app_id) == ApplicationState.RUNNING_IN_FOREGROUND
    assert driver.page_source  # screen can still be read
    assert before
