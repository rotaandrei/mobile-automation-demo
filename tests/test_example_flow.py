"""Template for a real flow in YOUR app, e.g. search for something.

1. Set your app's id in .env (ANDROID_APP_PACKAGE / IOS_BUNDLE_ID).
2. Open the app in Appium Inspector and copy the ids of the elements below.
3. Fill in the LOCATORS and delete the @pytest.mark.skip line.
"""

import pytest

from pages.base_page import BasePage

# Replace the placeholder values with the ids from Appium Inspector.
LOCATORS = {
    "android": {
        "search_button": BasePage.by_accessibility_id("Search"),
        "search_field": BasePage.by_id("com.example.app:id/search_input"),
        "first_result": BasePage.by_id("com.example.app:id/result_title"),
    },
    "ios": {
        "search_button": BasePage.by_accessibility_id("Search"),
        "search_field": BasePage.by_accessibility_id("Search field"),
        "first_result": BasePage.by_xpath(
            "(//XCUIElementTypeCell)[1]//XCUIElementTypeStaticText"),
    },
}

SEARCH_TERM = "hello"


@pytest.mark.skip(reason="Template: fill in LOCATORS for your app first")
def test_search_shows_results(driver, app_id, platform):
    page = BasePage(driver)
    ui = LOCATORS[platform]
    driver.activate_app(app_id)

    page.tap(ui["search_button"])
    page.type_text(ui["search_field"], SEARCH_TERM)
    if platform == "android":
        driver.hide_keyboard()

    title = page.text_of(ui["first_result"])
    page.screenshot(f"{platform}_search_results")

    assert SEARCH_TERM.lower() in title.lower()
