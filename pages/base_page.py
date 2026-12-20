"""Small helpers so tests read like steps: tap, type, swipe, wait."""

from pathlib import Path

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import settings

ARTIFACTS = Path(__file__).resolve().parent.parent / "artifacts"

# Locator shortcuts. Use them as e.g. BasePage.by_id("login_button")
ACCESSIBILITY_ID = AppiumBy.ACCESSIBILITY_ID
ID = AppiumBy.ID
XPATH = AppiumBy.XPATH


class BasePage:
    def __init__(self, driver, timeout: int | None = None):
        self.driver = driver
        self.timeout = timeout or settings.default_wait

    # ---------- locators ----------
    @staticmethod
    def by_accessibility_id(value: str):
        """Best choice: 'content-desc' on Android, 'name' on iOS."""
        return (ACCESSIBILITY_ID, value)

    @staticmethod
    def by_id(value: str):
        """Android resource-id (e.g. com.example:id/login) or iOS name."""
        return (ID, value)

    @staticmethod
    def by_xpath(value: str):
        """Last resort: slow and breaks easily."""
        return (XPATH, value)

    @staticmethod
    def by_text(text: str, platform: str):
        """Element whose visible text is exactly `text`."""
        if platform == "android":
            return (AppiumBy.ANDROID_UIAUTOMATOR,
                    f'new UiSelector().text("{text}")')
        return (AppiumBy.IOS_PREDICATE,
                f'label == "{text}" OR name == "{text}"')

    # ---------- waiting ----------
    def wait_for(self, locator, timeout: int | None = None):
        return WebDriverWait(self.driver, timeout or self.timeout).until(
            EC.presence_of_element_located(locator),
            message=f"Element not found: {locator}",
        )

    def is_visible(self, locator, timeout: int = 3) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    # ---------- actions ----------
    def tap(self, locator):
        self.wait_for(locator).click()

    def type_text(self, locator, text: str, clear: bool = True):
        el = self.wait_for(locator)
        if clear:
            el.clear()
        el.send_keys(text)

    def text_of(self, locator) -> str:
        return self.wait_for(locator).text

    def swipe_up(self, ratio: float = 0.6):
        """Scroll content down (finger moves up)."""
        size = self.driver.get_window_size()
        x = size["width"] // 2
        start_y = int(size["height"] * (0.5 + ratio / 2))
        end_y = int(size["height"] * (0.5 - ratio / 2))
        self.driver.swipe(x, start_y, x, end_y, 600)

    def swipe_down(self, ratio: float = 0.6):
        """Scroll content up (finger moves down)."""
        size = self.driver.get_window_size()
        x = size["width"] // 2
        start_y = int(size["height"] * (0.5 - ratio / 2))
        end_y = int(size["height"] * (0.5 + ratio / 2))
        self.driver.swipe(x, start_y, x, end_y, 600)

    def scroll_until_visible(self, locator, max_swipes: int = 8):
        for _ in range(max_swipes):
            if self.is_visible(locator, timeout=1):
                return self.driver.find_element(*locator)
            self.swipe_up()
        raise AssertionError(f"Not found after {max_swipes} swipes: {locator}")

    # ---------- evidence ----------
    def screenshot(self, name: str) -> Path:
        ARTIFACTS.mkdir(exist_ok=True)
        path = ARTIFACTS / f"{name}.png"
        self.driver.save_screenshot(str(path))
        return path

    def save_page_source(self, name: str) -> Path:
        """Saves the screen's element tree: handy for finding ids."""
        ARTIFACTS.mkdir(exist_ok=True)
        path = ARTIFACTS / f"{name}.xml"
        path.write_text(self.driver.page_source, encoding="utf-8")
        return path
