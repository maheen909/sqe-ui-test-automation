# SQE UI & Unit Test Automation (Flask Auth)

Automated testing suite for a Flask user authentication web application using **pytest**, **Selenium WebDriver (Page Object Model)**, and **GitHub Actions CI**.

## Project Structure
- `app.py` / `webapp/` — Flask application and HTML templates
- `pages/` — Selenium Page Object Model (`BasePage`, `HomePage`, `RegisterPage`, `LoginPage`, `DashboardPage`)
- `tests/unit/` — Flask unit & integration tests
- `tests/ui/` — End-to-end Selenium UI tests
- `.github/workflows/ci.yml` — Continuous Integration workflow

## Setup & Run Locally
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pytest -v
```
