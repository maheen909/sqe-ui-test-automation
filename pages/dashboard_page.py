from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class DashboardPage(BasePage):
    WELCOME_HEADING = (By.TAG_NAME, "h1")
    LOGOUT_BTN = (By.CSS_SELECTOR, "a.btn-danger")

    def load(self):
        self.open("/dashboard")
        return self

    def get_welcome_text(self):
        return self.find(self.WELCOME_HEADING).text.strip()

    def click_logout(self):
        self.click(self.LOGOUT_BTN)
