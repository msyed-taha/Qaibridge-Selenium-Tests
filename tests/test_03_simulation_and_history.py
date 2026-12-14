"""Running simulations and checking that each run is saved in PostgreSQL."""


def test_tc16_empty_circuit_stays_in_zero_state(page):
    page.run()
    assert page.probabilities() == {"|0⟩": "100.00%"}


def test_tc17_pauli_x_flips_the_qubit(page):
    page.add_gate("X", target=0)
    page.run()
    assert page.probabilities() == {"|1⟩": "100.00%"}


def test_tc18_hadamard_creates_equal_superposition(page):
    page.add_gate("H", target=0)
    page.run()
    assert page.probabilities() == {"|0⟩": "50.00%", "|1⟩": "50.00%"}
    assert "Not entangled" in page.result_summary()


def test_tc19_bell_circuit_is_entangled(page):
    page.set_qubits(2)
    page.add_gate("H", target=0)
    page.add_gate("CNOT", target=1, control=0)
    page.run()
    assert page.probabilities() == {"|00⟩": "50.00%", "|11⟩": "50.00%"}
    assert "Entangled" in page.result_summary()


def test_tc20_rotation_gate_uses_the_entered_angle(page):
    page.add_gate("RY", target=0, angle=1.0471975512)  # pi/3
    assert page.gate_items() == ["1. RY(1.047) · qubit 0"]
    page.run()
    assert page.probabilities() == {"|0⟩": "75.00%", "|1⟩": "25.00%"}


def test_tc21_result_summary_describes_the_circuit(page):
    page.set_qubits(3)
    for qubit in range(3):
        page.add_gate("H", target=qubit)
    page.run()
    summary = page.result_summary()
    assert "3 qubits" in summary and "3 gates" in summary
    assert len(page.probabilities()) == 8


def test_tc22_run_is_saved_and_listed_in_history(page):
    page.add_gate("X", target=0)
    page.run()
    run_id = page.saved_run_id()
    assert page.wait_for_history_entry(run_id) == f"#{run_id} · Free circuit"
    assert page.history_items()[0].startswith(f"#{run_id} ")


def test_tc23_saved_run_survives_page_reload(page):
    page.add_gate("H", target=0)
    page.run()
    run_id = page.saved_run_id()
    page.open()  # reload: history is read back from the database
    assert page.wait_for_history_entry(run_id).startswith(f"#{run_id} ")


def test_tc24_history_api_returns_the_saved_circuit(page):
    page.set_qubits(2)
    page.add_gate("SWAP", target=1, control=0)
    page.run()
    run_id = page.saved_run_id()
    runs = page.fetch_json("/api/history?limit=50")
    saved = next(run for run in runs if run["id"] == run_id)
    assert saved["num_qubits"] == 2
    assert saved["gates"] == [{"gate": "SWAP", "qubit": 1, "control_qubit": 0}]
