from docsure.solve import is_near, solve


def test_is_near():
    assert is_near(11800, 11000)  # 8/0 confusion
    assert is_near(1100, 11000)  # dropped trailing zero
    assert not is_near(12000, 19000)
    assert not is_near(11000, 11000)


def test_arithmetic_picks_the_consistent_total_over_the_likelier_one():
    probs = {"total": {50000: 0.6, 11000: 0.4}, "subtotal": {10000: 0.9}, "tax": {1000: 0.9}}
    assert solve(probs, None).values["total"] == 11000
    assert solve(probs, None, repair=False).values["total"] == 50000


def test_repairs_a_misread_digit():
    probs = {"total": {71000: 0.9}, "subtotal": {10000: 0.9}, "tax": {1000: 0.9}}
    result = solve(probs, items=10000)
    assert result.values["total"] == 11000 and result.repaired


def test_ambiguous_repair_is_not_applied():
    # 11800 != 10000 + 1000: either the total (11000) or the tax (1800) could be the misread one
    probs = {"total": {11800: 0.9}, "subtotal": {10000: 0.9}, "tax": {1000: 0.9}}
    result = solve(probs, items=10000)
    assert result.values["total"] == 11800 and result.values["tax"] == 1000 and not result.repaired


def test_does_not_invent_values_far_from_the_reading():
    probs = {"total": {99000: 0.9}, "subtotal": {10000: 0.9}, "tax": {1000: 0.9}}
    result = solve(probs, None)
    assert result.values["total"] in (99000, None) and not result.repaired


def test_empty_receipt():
    assert solve({}, None).values["total"] is None
