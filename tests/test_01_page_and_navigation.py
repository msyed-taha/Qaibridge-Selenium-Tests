"""Page load, API connectivity and module navigation."""

from conftest import By


def test_tc01_home_page_title_and_heading(page):
    assert "Quantum Learning Lab" in page.driver.title
    heading = page.driver.find_element(By.TAG_NAME, "h1").text
    assert "Build a circuit." in heading
    assert "See what it does." in heading


def test_tc02_footer_reports_api_connected(page):
    assert page.text("api-status") == "API connected"


def test_tc03_navigation_lists_the_three_modules(page):
    links = page.driver.find_elements(By.CSS_SELECTOR, ".module-nav a")
    assert [link.text for link in links] == ["01 · Simulator", "02 · Challenges", "03 · Run history"]
    assert [link.get_attribute("href").split("#")[1] for link in links] == ["simulator", "challenges", "history"]


def test_tc04_navigation_link_moves_to_module(page):
    page.click(page.driver.find_element(By.CSS_SELECTOR, '.module-nav a[href="#challenges"]'))
    page.wait.until(lambda d: d.current_url.endswith("#challenges"))
    assert page.is_visible("challenges")


def test_tc05_all_five_learning_challenges_are_listed(page):
    titles = [card.find_element(By.TAG_NAME, "h3").text for card in page.challenge_cards()]
    assert titles == [
        "Flip the bit",
        "Quantum coin",
        "Entangle two qubits",
        "All at once",
        "A reversible AND",
    ]
