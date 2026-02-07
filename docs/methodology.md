# Methodology

## Attack Methodology

### Phase 1: Reconnaissance

**Objective**: Gather information about the target system's RNG implementation

**Steps**:
1. **Identify RNG Type**
   - Analyze server responses and timestamps
   - Look for patterns in generated tokens
   - Check for information leakage in headers/responses

2. **Collect Samples**
   - Create multiple accounts to obtain session tokens
   - Observe password reset tokens
   - Record API responses with timestamps

**Tools Used**:
- `token_collector.py`
- Network traffic analysis (browser dev tools)
- Burp Suite / curl for API testing

**Findings**:
- Server uses time-based seed (leaked in `/server-info` endpoint)
- Token generation follows Linear Congruential Generator (LCG) pattern
- Parameters match common LCG implementation (Numerical Recipes)

---

### Phase 2: Cryptanalysis

**Objective**: Recover the internal state of the RNG

**Mathematical Approach**:

For a Linear Congruential Generator:
```
X(n+1) = (a * X(n) + c) mod m
```

Where:
- `X(n)` = current state
- `a` = multiplier (1664525)
- `c` = increment (1013904223)
- `m` = modulus (2^32)

**State Recovery Algorithm**:

1. **Collect Consecutive Outputs**
   ```
   Observe: X1, X2, X3, ..., Xn
   ```

2. **Apply LCG Formula**
   ```
   X2 = (a * X1 + c) mod m
   X3 = (a * X2 + c) mod m
   ```

3. **Solve for State**
   - If parameters (a, c, m) are known: directly verify
   - If unknown: use Z3 SMT solver to find parameters

4. **Verify Recovery**
   ```
   Predict X(n+1) and compare with actual
   Success rate should be 100%
   ```

**Tools Used**:
- `state_recovery.py`
- Z3 Theorem Prover
- Python mathematical libraries (NumPy)

**Results**:
- Successfully recovered state from 10 observed tokens
- Verification: 100% accuracy on next 100 predictions
- Time to recovery: <1 second

---

### Phase 3: Exploitation

**Objective**: Demonstrate real-world impact through session hijacking

**Attack Scenario**:

1. **Pre-compute Future Tokens**
   ```python
   # With recovered state, predict next 100 tokens
   future_tokens = predict_next_tokens(recovered_state, 100)
   ```

2. **Wait for Target to Login**
   - No active attack needed
   - Simply wait for legitimate user activity

3. **Hijack Session**
   ```
   GET /protected
   Header: X-Session-Token: <predicted_token>
   ```

**Proof of Concept**:
- Created test account to simulate victim
- Predicted exact session token before it was generated
- Successfully accessed protected resources
- Bypassed all authentication controls

**Tools Used**:
- `predictor.py`
- curl / Postman for API requests

**Impact**:
- Complete account takeover
- No suspicious activity (token is "valid")
- Works for password reset tokens too
- Scales to any number of users

---

### Phase 4: Defense Implementation

**Objective**: Demonstrate secure alternative using CSPRNG

**Secure Implementation**:

```python
import secrets

# CSPRNG (Cryptographically Secure PRNG)
token = secrets.token_hex(32)  # 256 bits of entropy
```

**Key Differences**:

| Property | Weak LCG | Secure CSPRNG |
|----------|----------|---------------|
| Entropy Source | Time (predictable) | OS kernel (/dev/urandom) |
| State Size | 32 bits | 256+ bits |
| Prediction | Possible after 2-3 outputs | Computationally infeasible |
| Standards | Not cryptographic | FIPS 140-2 compliant |

**Additional Security Measures**:
1. **Token Expiration**: 1-hour lifetime
2. **Rate Limiting**: 10 requests/minute
3. **Session Binding**: IP address validation
4. **Secure Storage**: Tokens not logged

**Verification**:
- Ran same attack tools against secure backend
- Prediction success rate: 0%
- State recovery: Failed (as expected)

---

### Phase 5: Statistical Analysis

**Objective**: Show that statistical randomness ≠ cryptographic security

**Tests Performed**:

1. **Frequency Test**
   - Checks if 0s and 1s appear equally
   - Both LCG and CSPRNG pass

2. **Runs Test**
   - Checks for patterns in sequences
   - Both pass

3. **Serial Test**
   - Checks for 2-bit pattern uniformity
   - Both pass

4. **Chi-Square Test**
   - Tests byte distribution
   - Both pass

5. **Kolmogorov-Smirnov Test**
   - Tests against uniform distribution
   - Both pass

**Key Insight**:
```
Statistical Tests:  LCG ✓  CSPRNG ✓
Cryptographic Test: LCG ✗  CSPRNG ✓

Conclusion: Statistical randomness is necessary but NOT sufficient
```

**Tools Used**:
- `randomness_tests.py`
- `comparison_charts.py`
- SciPy statistical libraries
- Matplotlib for visualization

---

## Ethical Considerations

**Scope**:
- All attacks performed on self-hosted systems
- No real user data involved
- Localhost-only testing (not exposed to internet)

**Disclosure**:
- This is a known vulnerability class (not a 0-day)
- Published in academic literature and security advisories
- Many real-world examples (Debian OpenSSL, casino hacks, etc.)

**Responsible Use**:
- Code includes warnings against unauthorized testing
- Educational purpose clearly stated
- Demonstrates both attack and defense

---

## Tools Summary

| Tool | Purpose | Language |
|------|---------|----------|
| `weak_rng.py` | Implement vulnerable LCG | Python |
| `vulnerable-backend/app.py` | Simulated risk control system | Python/Flask |
| `token_collector.py` | Gather tokens for analysis | Python |
| `state_recovery.py` | Recover RNG internal state | Python/Z3 |
| `predictor.py` | Predict future tokens | Python |
| `secure-backend/app.py` | Secure implementation | Python/Flask |
| `randomness_tests.py` | Statistical analysis | Python/SciPy |
| `comparison_charts.py` | Visualization | Python/Matplotlib |

---

## Timeline

**Actual Time Spent**:
- Day 1-2: Environment setup and vulnerable backend (8 hours)
- Day 3-4: Attack tool development (12 hours)
- Day 5: Secure implementation (4 hours)
- Day 6: Statistical analysis and visualization (6 hours)
- Day 7: Documentation and reporting (5 hours)

**Total**: ~35 hours

---

## Challenges Faced

1. **Z3 Solver Learning Curve**
   - Solution: Used direct mathematical approach for known parameters
   - Z3 included as alternative method

2. **Token Format Matching**
   - Backend generates tokens differently than expected
   - Solution: Reverse-engineered exact generation logic

3. **Statistical Test Implementation**
   - NIST suite is complex
   - Solution: Implemented core tests from scratch

4. **Visualization**
   - Making charts clear and informative
   - Solution: Multiple chart types showing different aspects

---

## Next Steps (If Extended)

1. **Additional RNG Types**
   - Mersenne Twister attack
   - Java `Random` class exploitation
   - PHP `mt_rand()` prediction

2. **Real-World Testing**
   - Analyze actual web applications (with permission)
   - Bug bounty submissions

3. **Hardware RNG**
   - Compare with true random number generators
   - Cost-benefit analysis for production systems

4. **Automated Testing**
   - Tool that detects weak RNG automatically
   - Integration into security scanners
