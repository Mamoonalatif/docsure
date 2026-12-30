import numpy as np

from docsure.calibrate import aurc, crc_threshold, selective_threshold, upper_bound


def draw(rng, n):
    scores = rng.random(n)
    return scores, rng.random(n) > scores  # error probability falls as the score rises


def test_crc_controls_the_joint_risk_on_average():
    rng = np.random.default_rng(0)
    risks = []
    for _ in range(300):
        s, w = draw(rng, 200)
        t = crc_threshold(s, w, 0.1)
        s2, w2 = draw(rng, 2000)
        risks.append(((s2 >= t) & w2).mean())
    assert np.mean(risks) <= 0.105


def test_selective_threshold_holds_with_high_probability():
    rng = np.random.default_rng(1)
    violations = 0
    for _ in range(300):
        s, w = draw(rng, 300)
        t = selective_threshold(s, w, 0.1, delta=0.1)
        true_error = (1 - t) / 2 if np.isfinite(t) else 0  # exact for this generator
        violations += true_error > 0.1
    assert violations / 300 <= 0.13


def test_nothing_certifiable_means_nothing_approved():
    assert selective_threshold(np.ones(10), np.zeros(10, bool), 0.05) == np.inf
    assert crc_threshold(np.ones(5), np.ones(5, bool), 0.1) == np.inf
    assert upper_bound(3, 3, 0.1) == 1.0


def test_aurc_rewards_good_ranking():
    wrong = np.array([False, False, True, True])
    assert aurc(np.array([4, 3, 2, 1]), wrong) < aurc(np.array([1, 2, 3, 4]), wrong)
