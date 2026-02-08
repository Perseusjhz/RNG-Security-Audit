#!/usr/bin/env python3
"""
Basic Test Script
Verifies that the vulnerable RNG is working correctly
"""

import sys
sys.path.insert(0, 'vulnerable_backend')

from weak_rng import WeakLCG


def test_lcg_deterministic():
    """Test that LCG produces same sequence with same seed"""
    print("[TEST 1] LCG Determinism")

    rng1 = WeakLCG(seed=12345)
    rng2 = WeakLCG(seed=12345)

    tokens1 = [rng1.generate_token(16) for _ in range(5)]
    tokens2 = [rng2.generate_token(16) for _ in range(5)]

    if tokens1 == tokens2:
        print("  ✓ PASS: Same seed produces same tokens")
        return True
    else:
        print("  ✗ FAIL: Tokens don't match")
        return False


def test_lcg_different_seeds():
    """Test that different seeds produce different sequences"""
    print("\n[TEST 2] LCG Different Seeds")

    rng1 = WeakLCG(seed=11111)
    rng2 = WeakLCG(seed=22222)

    token1 = rng1.generate_token(16)
    token2 = rng2.generate_token(16)

    if token1 != token2:
        print("  ✓ PASS: Different seeds produce different tokens")
        return True
    else:
        print("  ✗ FAIL: Tokens are identical (unlikely)")
        return False


def test_lcg_formula():
    """Test LCG formula correctness"""
    print("\n[TEST 3] LCG Formula")

    rng = WeakLCG(seed=1000)
    X0 = rng.get_state()

    # Known LCG parameters
    a, c, m = 1664525, 1013904223, 2**32

    # Generate next value
    X1_actual = rng.next()

    # Calculate expected value
    X1_expected = (a * X0 + c) % m

    if X1_actual == X1_expected:
        print(f"  ✓ PASS: LCG formula correct")
        print(f"    X0 = {X0}")
        print(f"    X1 = {X1_actual} (matches expected)")
        return True
    else:
        print(f"  ✗ FAIL: Formula mismatch")
        print(f"    Expected: {X1_expected}")
        print(f"    Got: {X1_actual}")
        return False


def test_token_format():
    """Test token format"""
    print("\n[TEST 4] Token Format")

    rng = WeakLCG(seed=99999)
    token = rng.generate_token(32)

    if len(token) == 32 and all(c in '0123456789abcdef' for c in token):
        print(f"  ✓ PASS: Token format correct")
        print(f"    Token: {token}")
        return True
    else:
        print(f"  ✗ FAIL: Invalid token format")
        print(f"    Token: {token}")
        return False


def test_state_recovery_concept():
    """Test basic state recovery concept"""
    print("\n[TEST 5] State Recovery Concept")

    # Create RNG with known seed
    rng = WeakLCG(seed=54321)
    initial_state = rng.get_state()

    # Generate some outputs
    outputs = [rng.next() for _ in range(5)]

    # "Attacker" observes first two outputs
    X1, X2 = outputs[0], outputs[1]

    # Known parameters
    a, c, m = 1664525, 1013904223, 2**32

    # Verify relationship
    expected_X2 = (a * X1 + c) % m

    if X2 == expected_X2:
        print("  ✓ PASS: State recovery concept works")
        print(f"    From X1={X1}, predicted X2={expected_X2}")
        print(f"    Actual X2={X2}")
        print("    → LCG state can be recovered!")
        return True
    else:
        print("  ✗ FAIL: Relationship doesn't hold")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print(" BASIC RNG TESTS")
    print("=" * 60)

    tests = [
        test_lcg_deterministic,
        test_lcg_different_seeds,
        test_lcg_formula,
        test_token_format,
        test_state_recovery_concept
    ]

    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"  ✗ ERROR: {e}")
            results.append(False)

    print("\n" + "=" * 60)
    print(" TEST SUMMARY")
    print("=" * 60)

    passed = sum(results)
    total = len(results)

    print(f"\nPassed: {passed}/{total}")

    if passed == total:
        print("\n✓ ALL TESTS PASSED")
        print("\nThe vulnerable RNG is working correctly.")
        print("Proceed to run the full attack demo.")
        return 0
    else:
        print("\n✗ SOME TESTS FAILED")
        print("\nPlease check the implementation.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
