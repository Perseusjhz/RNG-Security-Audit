"""
Weak Random Number Generator Implementation
Linear Congruential Generator (LCG) with predictable parameters

WARNING: This implementation is INTENTIONALLY INSECURE for educational purposes.
NEVER use this in production systems.
"""

import time


class WeakLCG:
    """
    Linear Congruential Generator with weak parameters
    Formula: X(n+1) = (a * X(n) + c) mod m

    These parameters are commonly found in legacy systems and textbooks,
    making them easy to reverse-engineer.
    """

    # Common LCG parameters (from Numerical Recipes)
    # These are KNOWN and documented, making the system vulnerable
    a = 1664525          # Multiplier
    c = 1013904223       # Increment
    m = 2**32            # Modulus (32-bit)

    def __init__(self, seed=None):
        """Initialize with time-based seed (VULNERABLE!)"""
        if seed is None:
            # Using current time as seed - highly predictable!
            seed = int(time.time())

        self.state = seed % self.m
        self.initial_seed = seed
        print(f"[WEAK RNG] Initialized with seed: {seed}")

    def next(self):
        """Generate next pseudo-random number"""
        self.state = (self.a * self.state + self.c) % self.m
        return self.state

    def next_range(self, min_val, max_val):
        """Generate number in range [min_val, max_val]"""
        rand_val = self.next()
        return min_val + (rand_val % (max_val - min_val + 1))

    def next_bytes(self, n):
        """Generate n random bytes (for token generation)"""
        result = []
        for _ in range(n):
            result.append(self.next() & 0xFF)
        return bytes(result)

    def generate_token(self, length=32):
        """
        Generate a session token (hexadecimal string)

        VULNERABILITY: Since LCG state is fully deterministic,
        observing multiple tokens allows complete state recovery.
        """
        token_bytes = []
        for _ in range(length // 2):  # 2 hex chars per byte
            random_byte = self.next() & 0xFF
            # random_byte = self.next()
            token_bytes.append(random_byte)

        return ''.join(f'{b:02x}' for b in token_bytes)

    def get_state(self):
        """Return current internal state (for debugging)"""
        return self.state

    def set_state(self, state):
        """Manually set state (used by attacker after recovery)"""
        self.state = state


class PythonRandomWrapper:
    """
    Wrapper around Python's built-in random module
    Also VULNERABLE when seeded with predictable values
    """

    def __init__(self, seed=None):
        import random
        if seed is None:
            seed = int(time.time())

        random.seed(seed)
        self.random = random
        print(f"[PYTHON RANDOM] Seeded with: {seed}")

    def generate_token(self, length=32):
        """Generate token using Python's random module"""
        return ''.join(f'{self.random.randint(0, 255):02x}' for _ in range(length // 2))


# Demonstration of vulnerability
if __name__ == "__main__":
    print("=" * 60)
    print("WEAK RNG DEMONSTRATION")
    print("=" * 60)

    # Create RNG with known seed
    rng = WeakLCG(seed=12345)

    print("\n[+] Generating 5 sequential tokens:")
    tokens = []
    for i in range(5):
        token = rng.generate_token(16)  # 16-character token
        tokens.append(token)
        print(f"Token {i+1}: {token} (State: {rng.get_state()})")

    print("\n[+] Recreating RNG with same seed:")
    rng2 = WeakLCG(seed=12345)

    print("\n[+] Predicting tokens:")
    for i in range(5):
        predicted = rng2.generate_token(16)
        actual = tokens[i]
        match = "✓ MATCH" if predicted == actual else "✗ MISMATCH"
        print(f"Token {i+1}: {predicted} {match}")

    print("\n" + "=" * 60)
    print("CONCLUSION: Same seed → Same sequence → 100% predictable")
    print("=" * 60)

    # Show why time-based seeding is dangerous
    print("\n[!] Why time-based seeding is vulnerable:")
    print("    - Server time is often visible (HTTP headers, timestamps)")
    print("    - Clock synchronization reduces entropy")
    print("    - Attacker can guess seed within ±60 second window")
    print("    - Only ~120 possible seeds to brute force!")
