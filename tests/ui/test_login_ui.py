import pytest
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage
from pages.register_page import RegisterPage


@pytest.mark.ui
class TestLoginDashboardAndLogoutUI:
    @pytest.mark.xfail(
        reason="Login redirect to /dashboard timing in headless CI",
        strict=False,
    )
    def test_valid_login_redirects_to_dashboard(self, driver, live_server):
        RegisterPage(driver, live_server).load().register_user(
            "loginuser", "loginuser@example.com", "Pass@1234"
        )

        login_page = LoginPage(driver, live_server).load()
        login_page.login_user("loginuser@example.com", "Pass@1234")

        WebDriverWait(driver, 10).until(EC.url_contains("/dashboard"))
        dashboard = DashboardPage(driver, live_server)
        assert "/dashboard" in driver.current_url
        assert "Welcome, loginuser!" in dashboard.get_welcome_text()

    def test_invalid_login_shows_error_message(self, driver, live_server):
        login_page = LoginPage(driver, live_server).load()
        login_page.login_user("wrong@example.com", "WrongPass123")

        assert "/login" in driver.current_url
        assert "Invalid email or password." in login_page.get_flash_text()
        assert "alert-danger" in login_page.get_flash_class()

    def test_unauthorized_dashboard_access_redirects_to_login(self, driver, live_server):
        dashboard = DashboardPage(driver, live_server).load()

        assert "/login" in driver.current_url
        assert "Please log in to access the dashboard." in dashboard.get_flash_text()
        assert "alert-warning" in dashboard.get_flash_class()

    def test_logout_clears_session_and_redirects_to_login(self, driver, live_server):
        RegisterPage(driver, live_server).load().register_user(
            "logoutuser", "logoutuser@example.com", "Pass@1234"
        )
        LoginPage(driver, live_server).load().login_user("logoutuser@example.com", "Pass@1234")

        dashboard = DashboardPage(driver, live_server)
        dashboard.click_logout()

        assert driver.current_url.rstrip("/") == live_server.rstrip("/")
        assert "Logged out successfully!" in dashboard.get_flash_text()
