"""
Statistical Randomness Tests
Compares weak LCG vs secure CSPRNG

Tests implemented:
1. Frequency (Monobit) Test
2. Runs Test
3. Serial Test (2-bit patterns)
4. Chi-Square Test
5. Kolmogorov-Smirnov Test

NOTE: Statistical randomness ≠ Cryptographic security!
LCG may pass statistical tests but still be predictable.
"""

import sys
import json
import math
from collections import Counter
from scipy import stats
import numpy as np


class RandomnessTests:
    """
    Implements basic statistical tests for randomness
    Based on NIST SP 800-22 principles
    """

    def __init__(self, data_bytes):
        """
        Args:
            data_bytes: List of byte values (0-255)
        """
        self.data = data_bytes
        self.bits = self._bytes_to_bits(data_bytes)

    def _bytes_to_bits(self, bytes_list):
        """Convert bytes to bit string"""
        bits = []
        for byte in bytes_list:
            for i in range(8):
                bits.append((byte >> (7 - i)) & 1)
        return bits

    def frequency_test(self):
        """
        Frequency (Monobit) Test
        Tests if the number of 0s and 1s are approximately equal

        Returns:
            (pass/fail, p_value, statistics)
        """
        n = len(self.bits)
        ones = sum(self.bits)
        zeros = n - ones

        # Calculate test statistic
        s = abs(ones - zeros) / math.sqrt(n)

        # P-value (using normal approximation)
        p_value = math.erfc(s / math.sqrt(2))

        # Pass if p_value > 0.01
        passed = p_value >= 0.01

        return {
            'test': 'Frequency (Monobit) Test',
            'passed': passed,
            'p_value': p_value,
            'ones': ones,
            'zeros': zeros,
            'expected_ratio': 0.5,
            'actual_ratio': ones / n
        }

    def runs_test(self):
        """
        Runs Test
        Tests for the number of runs (sequences of same bit)

        A run is an uninterrupted sequence of identical bits
        """
        n = len(self.bits)
        ones = sum(self.bits)
        pi = ones / n

        # Count runs
        runs = 1
        for i in range(1, len(self.bits)):
            if self.bits[i] != self.bits[i-1]:
                runs += 1

        # Expected number of runs
        expected_runs = (2 * ones * (n - ones) / n) + 1

        # Test statistic
        if ones == 0 or ones == n:
            p_value = 0
        else:
            numerator = abs(runs - expected_runs)
            denominator = 2 * math.sqrt(2 * n) * pi * (1 - pi)
            test_stat = numerator / denominator
            p_value = math.erfc(test_stat)

        passed = p_value >= 0.01

        return {
            'test': 'Runs Test',
            'passed': passed,
            'p_value': p_value,
            'runs': runs,
            'expected_runs': expected_runs
        }

    def serial_test(self):
        """
        Serial Test (2-bit patterns)
        Tests for uniformity of 2-bit overlapping patterns
        """
        n = len(self.bits) - 1  # Overlapping pairs

        # Count 2-bit patterns
        patterns = {
            '00': 0,
            '01': 0,
            '10': 0,
            '11': 0
        }

        for i in range(n):
            pattern = f"{self.bits[i]}{self.bits[i+1]}"
            patterns[pattern] += 1

        # Chi-square test
        expected = n / 4
        chi_square = sum((obs - expected)**2 / expected for obs in patterns.values())

        # P-value (chi-square distribution with 3 degrees of freedom)
        p_value = 1 - stats.chi2.cdf(chi_square, df=3)

        passed = p_value >= 0.01

        return {
            'test': 'Serial Test (2-bit patterns)',
            'passed': passed,
            'p_value': p_value,
            'chi_square': chi_square,
            'patterns': patterns,
            'expected_per_pattern': expected
        }

    def byte_frequency_test(self):
        """
        Byte-level frequency test
        Tests if all byte values appear with similar frequency
        """
        byte_counts = Counter(self.data)

        # Expected frequency
        n = len(self.data)
        expected = n / 256

        # Chi-square test
        chi_square = sum(
            (count - expected)**2 / expected
            for count in byte_counts.values()
        )

        # P-value (chi-square with 255 degrees of freedom)
        p_value = 1 - stats.chi2.cdf(chi_square, df=255)

        passed = p_value >= 0.01

        return {
            'test': 'Byte Frequency Test',
            'passed': passed,
            'p_value': p_value,
            'chi_square': chi_square,
            'unique_bytes': len(byte_counts),
            'expected_unique': 256
        }

    def kolmogorov_smirnov_test(self):
        """
        Kolmogorov-Smirnov Test
        Tests if byte values follow uniform distribution
        """
        # Normalize bytes to [0, 1]
        normalized = np.array(self.data) / 255.0

        # KS test against uniform distribution
        statistic, p_value = stats.kstest(normalized, 'uniform')

        passed = p_value >= 0.01

        return {
            'test': 'Kolmogorov-Smirnov Test',
            'passed': passed,
            'p_value': p_value,
            'statistic': statistic
        }

    def run_all_tests(self):
        """Run all statistical tests"""
        results = [
            self.frequency_test(),
            self.runs_test(),
            self.serial_test(),
            self.byte_frequency_test(),
            self.kolmogorov_smirnov_test()
        ]

        passed_count = sum(1 for r in results if r['passed'])
        total_count = len(results)

        return {
            'results': results,
            'passed': passed_count,
            'total': total_count,
            'pass_rate': passed_count / total_count,
            'overall_pass': passed_count >= (total_count * 0.8)  # 80% threshold
        }


def load_token_bytes(filename):
    """Extract bytes from token JSON file"""
    with open(filename, 'r') as f:
        data = json.load(f)
        tokens = data['tokens']

    all_bytes = []
    for token_data in tokens:
        token_hex = token_data['token_hex']
        # Convert hex to bytes
        for i in range(0, len(token_hex), 2):
            byte_val = int(token_hex[i:i+2], 16)
            all_bytes.append(byte_val)

    return all_bytes


def compare_systems():
    """
    Compare weak LCG vs secure CSPRNG
    """
    print("=" * 70)
    print(" STATISTICAL RANDOMNESS COMPARISON")
    print("=" * 70)

    # Test 1: Weak LCG
    print("\n[+] Testing WEAK LCG (Vulnerable Backend)...")
    try:
        weak_bytes = load_token_bytes('../results/collected_tokens.json')
        print(f"    Loaded {len(weak_bytes)} bytes from LCG")

        weak_tester = RandomnessTests(weak_bytes)
        weak_results = weak_tester.run_all_tests()

        print(f"\n    Results: {weak_results['passed']}/{weak_results['total']} tests passed")
        print(f"    Pass rate: {weak_results['pass_rate']*100:.1f}%")

    except FileNotFoundError:
        print("    [!] No weak LCG data found")
        weak_results = None

    # Test 2: Secure CSPRNG
    print("\n[+] Testing SECURE CSPRNG...")
    print("    Generating fresh CSPRNG data...")

    import secrets
    secure_bytes = [secrets.randbelow(256) for _ in range(len(weak_bytes) if weak_bytes else 10000)]

    secure_tester = RandomnessTests(secure_bytes)
    secure_results = secure_tester.run_all_tests()

    print(f"\n    Results: {secure_results['passed']}/{secure_results['total']} tests passed")
    print(f"    Pass rate: {secure_results['pass_rate']*100:.1f}%")

    # Detailed comparison
    print("\n" + "=" * 70)
    print(" DETAILED TEST RESULTS")
    print("=" * 70)

    if weak_results:
        print("\n{:<35} {:<15} {:<15}".format("Test", "Weak LCG", "Secure CSPRNG"))
        print("-" * 70)

        for weak, secure in zip(weak_results['results'], secure_results['results']):
            weak_status = "✓ PASS" if weak['passed'] else "✗ FAIL"
            secure_status = "✓ PASS" if secure['passed'] else "✗ FAIL"

            print("{:<35} {:<15} {:<15}".format(
                weak['test'],
                weak_status,
                secure_status
            ))

    # Summary
    print("\n" + "=" * 70)
    print(" SUMMARY")
    print("=" * 70)

    print("\n⚠️  CRITICAL INSIGHT:")
    print("    Both systems may pass statistical tests!")
    print("    Statistical randomness ≠ Cryptographic security")
    print()
    print("    ✗ LCG: Statistically random but PREDICTABLE")
    print("    ✓ CSPRNG: Statistically random AND unpredictable")

    # Save results
    output = {
        'weak_lcg': weak_results,
        'secure_csprng': secure_results,
        'conclusion': 'Statistical tests alone are insufficient for cryptographic applications'
    }

    with open('../results/statistical_analysis.json', 'w') as f:
        json.dump(output, f, indent=2)

    print("\n[+] Results saved to statistical_analysis.json")


def main():
    compare_systems()


if __name__ == "__main__":
    main()
