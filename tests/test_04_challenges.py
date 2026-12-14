"""Guided learning challenges and their saved progress."""


def test_tc25_starting_a_challenge_prepares_the_circuit(page):
    page.add_gate("H", target=0)
    page.start_challenge("bell")
    assert page.element("qubit-count").get_attribute("value") == "2"
    assert page.gate_items() == []
    assert page.status() == "Challenge selected: Entangle two qubits. Build its circuit above."


def test_tc26_correct_answer_passes_flip_challenge(page):
    page.start_challenge("flip")
    page.add_gate("X", target=0)
    page.run()
    assert "Challenge passed ✓" in page.result_summary()
    page.wait.until(lambda d: "Completed ✓" in page.challenge_card("flip").text)


def test_tc27_wrong_answer_does_not_pass_challenge(page):
    page.start_challenge("coin")
    page.add_gate("X", target=0)
    page.run()
    assert "Challenge not complete yet" in page.result_summary()
    run_id = page.saved_run_id()
    assert page.wait_for_history_entry(run_id) == f"#{run_id} · Quantum coin · Challenge not complete"


def test_tc28_toffoli_challenge_builds_state_111(page):
    page.start_challenge("and")
    page.add_gate("X", target=0)
    page.add_gate("X", target=1)
    page.add_gate("CCX", target=2, control=0, control2=1)
    page.run()
    assert page.probabilities() == {"|111⟩": "100.00%"}
    assert "Challenge passed ✓" in page.result_summary()
    run_id = page.saved_run_id()
    assert page.wait_for_history_entry(run_id) == f"#{run_id} · A reversible AND · Challenge passed"
