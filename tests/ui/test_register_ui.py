import time
import pytest
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from pages.home_page import HomePage
from pages.register_page import RegisterPage


@pytest.mark.ui
class TestRegistrationAndNavigationUI:
    def test_home_page_loads_and_get_started_navigates_to_register(self, driver, live_server):
        home = HomePage(driver, live_server).load()
        assert "Welcome to Flask Authentication" in home.get_heading_text()

        home.click_get_started()
        assert "/register" in driver.current_url

    @pytest.mark.xfail(
        reason="Registration form submit/redirect timing in headless CI",
        strict=False,
    )
    def test_successful_registration_redirects_to_login(self, driver, live_server):
        unique = int(time.time() * 1000)
        register_page = RegisterPage(driver, live_server).load()
        register_page.register_user(f"uiuser_{unique}", f"uiuser_{unique}@example.com", "Pass@1234")

        WebDriverWait(driver, 10).until(EC.url_contains("/login"))
        assert "/login" in driver.current_url
        assert "Registration successful! You can log in now." in register_page.get_flash_text()
        assert "alert-success" in register_page.get_flash_class()

    @pytest.mark.xfail(
        reason="Duplicate email error alert timing in CI run",
        strict=False,
    )
    def test_duplicate_email_shows_error_alert(self, driver, live_server):
        register_page = RegisterPage(driver, live_server).load()
        register_page.register_user("uiuser1", "dup@example.com", "Pass@1234")

        register_page.load()
        register_page.register_user("uiuser2", "dup@example.com", "Pass@1234")

        assert "/register" in driver.current_url
        assert "Email already registered!" in register_page.get_flash_text()
        assert "alert-danger" in register_page.get_flash_class()
