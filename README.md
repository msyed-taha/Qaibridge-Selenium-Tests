# Qaibridge Selenium Tests

Automated UI tests for the [Qaibridge quantum learning lab](https://github.com/msyed-taha/Qaibridge-Assignment3) (DevOps Assignment 3, Part I). The suite has 28 Selenium test cases written in Python with pytest, and it drives **headless Google Chrome**.

| Module | Tests | What is covered |
|---|---|---|
| `test_01_page_and_navigation.py` | TC01–TC05 | Page title, API status, module navigation, challenge list |
| `test_02_circuit_builder.py` | TC06–TC15 | Gate controls, adding/removing/clearing gates, client-side validation, 40-gate limit |
| `test_03_simulation_and_history.py` | TC16–TC24 | Simulation results (X, H, Bell state, RY angle, 3-qubit superposition), runs saved to PostgreSQL and shown in history |
| `test_04_challenges.py` | TC25–TC28 | Starting challenges, passing and failing answers, saved challenge progress |

`tests/conftest.py` starts Chrome with `--headless=new`, `--no-sandbox` and `--disable-dev-shm-usage`, and holds a small page object for the app. The app URL comes from the `BASE_URL` environment variable (default `http://localhost:8083`).

## Run in Docker (how Jenkins runs it)

The `Dockerfile` builds a test-runner image with Python, Selenium, Google Chrome stable and the matching ChromeDriver:

```sh
docker build -t qaibridge-selenium-tests .
docker run --rm --shm-size=1g --network qaibridge-a3-net \
  -e BASE_URL=http://qaibridge-a3-app:8000 qaibridge-selenium-tests
```

The Jenkins pipeline in the application repository checks out this repository, builds this image, and runs the suite against the freshly deployed app. It writes `reports/selenium-junit.xml` and `reports/selenium-report.html`. `tools/junit_summary.py` turns the JUnit XML into the HTML table that is emailed to the commit author.

## Run locally

```sh
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
BASE_URL=http://localhost:8083 python -m pytest
```

Selenium Manager downloads a ChromeDriver matching the local Chrome when `CHROMEDRIVER` is not set.
