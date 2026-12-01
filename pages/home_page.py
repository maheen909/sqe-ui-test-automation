from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class HomePage(BasePage):
    HEADING = (By.TAG_NAME, "h1")
    GET_STARTED_BTN = (By.CSS_SELECTOR, "a.btn-success")

    def load(self):
        self.open("/")
        return self

    def get_heading_text(self):
        return self.find(self.HEADING).text.strip()

    def click_get_started(self):
        self.click(self.GET_STARTED_BTN)