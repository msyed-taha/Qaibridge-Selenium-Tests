"""Shared fixtures: a headless Chrome driver and a page helper for the Qaibridge app."""

import os
import time

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import ElementClickInterceptedException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

# In Jenkins the tests run in a container on the app's Docker network (see the Jenkinsfile).
BASE_URL = os.environ.get("BASE_URL", "http://localhost:8083").rstrip("/")
WAIT_SECONDS = int(os.environ.get("WAIT_SECONDS", "20"))
RUNNING_STATUS = "Simulating and saving your run…"


@pytest.fixture(scope="session")
def driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1366,900")
    if os.environ.get("CHROME_BIN"):
        options.binary_location = os.environ["CHROME_BIN"]
    # The Docker image provides a matching ChromeDriver; locally, Selenium Manager finds one.
    service = Service(os.environ["CHROMEDRIVER"]) if os.environ.get("CHROMEDRIVER") else Service()
    chrome = webdriver.Chrome(options=options, service=service)
    chrome.set_page_load_timeout(30)
    yield chrome
    chrome.quit()


class QaibridgePage:
    """Page object for the single-page Qaibridge UI."""

    def __init__(self, driver):
        self.driver = driver
        # The UI re-renders lists after each run, so retry on stale elements.
        self.wait = WebDriverWait(driver, WAIT_SECONDS, ignored_exceptions=(StaleElementReferenceException,))

    # Navigation -----------------------------------------------------------
    def open(self):
        self.driver.get(BASE_URL + "/")
        self.wait.until(lambda d: self.text("api-status") == "API connected")
        self.wait.until(lambda d: len(self.challenge_cards()) == 5)
        self.wait.until(lambda d: "Loading" not in self.text("history-list"))
        return self

    def element(self, element_id):
        return self.driver.find_element(By.ID, element_id)

    def text(self, element_id):
        return self.element(element_id).text.strip()

    def click(self, element):
        # The app's CSS uses smooth scrolling, so scroll instantly and retry while it settles.
        for attempt in range(10):
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center', behavior: 'instant'});", element
            )
            try:
                element.click()
                return
            except ElementClickInterceptedException:
                if attempt == 9:
                    raise
                time.sleep(0.2)

    def is_visible(self, element_id):
        return self.element(element_id).is_displayed()

    # Circuit builder ------------------------------------------------------
    def set_qubits(self, count):
        Select(self.element("qubit-count")).select_by_value(str(count))

    def choose_gate(self, gate):
        Select(self.element("gate-name")).select_by_visible_text(gate)

    def set_target(self, qubit):
        Select(self.element("target-qubit")).select_by_value(str(qubit))

    def set_control(self, qubit):
        Select(self.element("control-qubit")).select_by_value(str(qubit))

    def set_second_control(self, qubit):
        Select(self.element("second-control")).select_by_value(str(qubit))

    def set_angle(self, radians):
        field = self.element("gate-angle")
        field.clear()
        field.send_keys(str(radians))

    def add_gate(self, gate, target=0, control=None, control2=None, angle=None):
        self.choose_gate(gate)
        self.set_target(target)
        if control is not None:
            self.set_control(control)
        if control2 is not None:
            self.set_second_control(control2)
        if angle is not None:
            self.set_angle(angle)
        self.click(self.element("add-gate"))

    def gate_items(self):
        return [item.text for item in self.driver.find_elements(By.CSS_SELECTOR, "#gate-list .gate-item span")]

    def status(self):
        return self.text("simulation-status")

    # Simulation -----------------------------------------------------------
    def run(self):
        self.click(self.element("run-circuit"))
        self.wait.until(lambda d: self.status() != RUNNING_STATUS)
        self.wait.until(lambda d: self.element("run-circuit").is_enabled())
        assert self.status() == "Run completed and saved.", self.status()
        return self

    def probabilities(self):
        rows = self.driver.find_elements(By.CSS_SELECTOR, "#result-panel .probability-table tbody tr")
        table = {}
        for row in rows:
            state, probability = (cell.text for cell in row.find_elements(By.TAG_NAME, "td"))
            table[state] = probability
        return table

    def result_summary(self):
        return [span.text for span in self.driver.find_elements(By.CSS_SELECTOR, "#result-panel .result-summary span")]

    def saved_run_id(self):
        for item in self.result_summary():
            if item.startswith("Saved run #"):
                return int(item.removeprefix("Saved run #"))
        raise AssertionError("The result did not show a saved run id.")

    # Challenges and history -----------------------------------------------
    def challenge_cards(self):
        return self.driver.find_elements(By.CSS_SELECTOR, "#challenge-list .challenge-card")

    def challenge_card(self, challenge_id):
        button = self.driver.find_element(By.CSS_SELECTOR, f'[data-challenge="{challenge_id}"]')
        return button.find_element(By.XPATH, "./ancestor::article")

    def start_challenge(self, challenge_id):
        self.click(self.driver.find_element(By.CSS_SELECTOR, f'[data-challenge="{challenge_id}"]'))

    def fetch_json(self, path):
        """Call the app's API from inside the browser page and return the parsed JSON."""
        return self.driver.execute_async_script(
            "const done = arguments[arguments.length - 1];"
            "fetch(arguments[0]).then((response) => response.json()).then(done);",
            path,
        )

    def history_items(self):
        return [item.text for item in self.driver.find_elements(By.CSS_SELECTOR, "#history-list .history-item strong")]

    def wait_for_history_entry(self, run_id):
        self.wait.until(lambda d: any(item.startswith(f"#{run_id} ") for item in self.history_items()))
        return next(item for item in self.history_items() if item.startswith(f"#{run_id} "))


@pytest.fixture
def page(driver):
    return QaibridgePage(driver).open()


@pytest.fixture
def wait(driver):
    return WebDriverWait(driver, WAIT_SECONDS)


__all__ = ["BASE_URL", "By", "EC", "QaibridgePage"]
