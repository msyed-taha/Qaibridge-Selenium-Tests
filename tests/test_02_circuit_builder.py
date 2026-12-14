"""Circuit builder: gate controls, client-side validation and circuit editing."""


def test_tc06_new_circuit_shows_empty_state(page):
    assert page.is_visible("empty-circuit")
    assert page.gate_items() == []


def test_tc07_qubit_count_sets_available_target_qubits(page):
    page.set_qubits(3)
    options = page.element("target-qubit").find_elements("tag name", "option")
    assert [option.text for option in options] == ["Qubit 0", "Qubit 1", "Qubit 2"]


def test_tc08_added_gate_appears_in_circuit(page):
    page.add_gate("H", target=0)
    assert page.gate_items() == ["1. H · qubit 0"]
    assert not page.is_visible("empty-circuit")


def test_tc09_gate_can_be_removed_from_circuit(page):
    page.add_gate("X", target=0)
    page.add_gate("H", target=0)
    page.click(page.driver.find_element("css selector", '[data-remove="0"]'))
    assert page.gate_items() == ["1. H · qubit 0"]


def test_tc10_clear_circuit_removes_all_gates(page):
    page.add_gate("X", target=0)
    page.add_gate("Z", target=0)
    page.click(page.element("clear-gates"))
    assert page.gate_items() == []
    assert page.status() == "Circuit cleared."


def test_tc11_gate_type_shows_only_relevant_fields(page):
    page.choose_gate("H")
    assert not page.is_visible("control-field") and not page.is_visible("angle-field")
    page.choose_gate("CNOT")
    assert page.is_visible("control-field") and not page.is_visible("second-control-field")
    page.choose_gate("CCX")
    assert page.is_visible("control-field") and page.is_visible("second-control-field")
    page.choose_gate("RY")
    assert page.is_visible("angle-field") and not page.is_visible("control-field")


def test_tc12_controlled_gate_rejects_control_equal_to_target(page):
    page.set_qubits(2)
    page.add_gate("CNOT", target=0, control=0)
    assert page.status() == "Choose a control qubit different from the target."
    assert page.gate_items() == []


def test_tc13_toffoli_requires_three_different_qubits(page):
    page.set_qubits(3)
    page.add_gate("CCX", target=2, control=0, control2=0)
    assert page.status() == "CCX needs three different qubits."
    assert page.gate_items() == []


def test_tc14_changing_qubit_count_clears_circuit(page):
    page.add_gate("X", target=0)
    page.set_qubits(2)
    assert page.gate_items() == []
    assert page.status() == "Circuit cleared after changing its qubit count."


def test_tc15_circuit_is_limited_to_forty_gates(page):
    page.choose_gate("X")
    add_button = page.element("add-gate")
    for _ in range(40):
        page.click(add_button)
    assert len(page.gate_items()) == 40
    page.click(add_button)
    assert len(page.gate_items()) == 40
    assert page.status() == "The circuit limit is 40 gates."
