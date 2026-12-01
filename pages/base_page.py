from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    FLASH_MESSAGE = (By.ID, "flash-message")
    NAV_BRAND = (By.ID, "navbar-brand")
    NAV_REGISTER = (By.ID, "register-link")
    NAV_LOGIN = (By.ID, "login-link")
    NAV_DASHBOARD = (By.ID, "dashboard-link")
    NAV_LOGOUT = (By.ID, "logout-link")

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 10)

    def open(self, path="/"):
        self.driver.get(f"{self.base_url}{path}")

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        element = self.wait.until(EC.element_to_be_clickable(locator))
        element.click()

    def type_text(self, locator, text):
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def get_flash_text(self):
        return self.find(self.FLASH_MESSAGE).text.strip()

    def get_flash_class(self):
        return self.find(self.FLASH_MESSAGE).get_attribute("class")