# Project Proposal

## Title
**Risk Control Audit: Predictability Analysis of Pseudo-Random Number Generators (PRNG) in Session Management**

## Background

Randomness is the cornerstone of modern risk control systems. From session IDs and CSRF tokens to MFA codes and password reset links, every security mechanism depends on the unpredictability of generated values. However, many implementations mistakenly use **statistically random** but **cryptographically predictable** generators.

### The Problem
A Linear Congruential Generator (LCG) or Mersenne Twister may produce uniformly distributed numbers that pass basic statistical tests, yet an attacker can fully reconstruct the internal state by observing a small sequence of outputs. Once the state is known, all future outputs become deterministic.

### Real-World Impact
- **CVE-2008-0166**: Debian OpenSSL used predictable RNG, compromising millions of SSL certificates
- **PHP mt_rand()**: Multiple vulnerabilities due to Mersenne Twister predictability
- **Casino RNG Attacks**: Slot machines hacked by predicting PRNG sequences

## Objective

This project investigates the vulnerability of weak Pseudo-Random Number Generators (PRNGs) in the context of a risk control system's session management. The goal is to:

1. **Demonstrate** how weak RNGs can be exploited
2. **Quantify** the security impact through statistical analysis
3. **Provide** remediation strategies using Cryptographically Secure PRNGs (CSPRNG)

## Scope

### In Scope
- Linear Congruential Generator (LCG) analysis
- State recovery attack implementation
- Session hijacking demonstration
- Statistical randomness testing (NIST suite)
- Secure implementation using Python `secrets` module

### Out of Scope
- Hardware RNG analysis
- Quantum random number generation
- Side-channel attacks (timing, power analysis)
- Distributed system randomness

## Methodology

### Phase 1: Vulnerable System Simulation (Day 1-2)
**Deliverable**: A Flask-based web application that mimics a risk control backend

**Implementation**:
- User registration and login system
- Session token generation using **weak LCG**
- Password reset functionality with predictable tokens
- API endpoints to observe token generation

**Vulnerability**: The system uses `random.seed(int(time.time()))` and a custom LCG with known parameters:
```
X(n+1) = (a * X(n) + c) mod m
```

### Phase 2: Cryptanalysis & Attack Tools (Day 3-4)
**Deliverable**: Python scripts to perform state recovery

**Algorithm**:
1. **Data Collection**: Request 10-50 session tokens from the vulnerable API
2. **State Recovery**:
   - For LCG: Solve system of linear equations to find `a`, `c`, `m`
   - Use Z3 SMT solver for constraint solving
3. **Prediction**: Calculate next N tokens with 100% accuracy
4. **Exploitation**: Demonstrate account takeover

**Technical Challenges**:
- Handling modular arithmetic
- Dealing with unknown parameters
- Optimizing solver performance

### Phase 3: Statistical Analysis & Defense (Day 5-6)
**Deliverable**: Comparative analysis and secure implementation

**Statistical Tests**:
- Frequency (Monobit) Test
- Runs Test
- Serial Test
- Approximate Entropy Test
- (Optional) Full NIST SP 800-22 suite

**Defense Implementation**:
- Replace `random` with `secrets.SystemRandom()`
- Use OS-provided CSPRNG (`/dev/urandom` on Linux, `CryptGenRandom` on Windows)
- Implement token expiration and rate limiting
- Add entropy mixing from multiple sources

**Validation**:
- Re-run attack tools against secure backend
- Verify prediction success rate drops to 0%
- Show computational infeasibility of state recovery

### Phase 4: Documentation & Reporting (Day 7)
**Deliverable**: Comprehensive technical report

**Contents**:
- Mathematical analysis of LCG vulnerabilities
- Attack demonstration with screenshots
- Statistical test results (graphs and tables)
- Before/after security comparison
- Recommendations for production systems

## Expected Outcomes

### Quantitative Results
| Metric | Before (LCG) | After (CSPRNG) |
|--------|--------------|----------------|
| State Recovery Time | <1 second | Infeasible (2^256 operations) |
| Prediction Accuracy | 100% | 0% |
| NIST Test Pass Rate | ~40% | 100% |
| Entropy per Bit | ~12 bits | 256+ bits |

### Qualitative Insights
- Understand why statistical randomness ≠ cryptographic security
- Learn practical cryptanalysis techniques
- Gain experience with constraint solvers (Z3)
- Develop secure coding practices

## Why This Topic?

### Alignment with Course Goals
Risk control systems are fundamentally about **unpredictability**:
- **Fraud detection**: Unpredictable challenge questions
- **Authentication**: Unpredictable session IDs
- **Rate limiting**: Unpredictable token buckets

A compromised RNG renders all these controls useless.

### One-Week Feasibility
- **Day 1-2**: Implementation is straightforward (Flask + basic crypto)
- **Day 3-4**: Attack complexity provides depth (not just script kiddie work)
- **Day 5-6**: Statistical analysis adds academic rigor
- **Day 7**: Documentation synthesizes findings

### Demonstration Impact
Unlike passive vulnerabilities (e.g., weak encryption), RNG attacks are **interactive and visual**:
- "I observe 10 tokens → I predict the 11th → I log in as you"
- This makes for compelling presentations and clearly shows the security impact

## Risk Mitigation

### Project Risks
1. **Z3 Solver Complexity**: Mitigation: Start with simple LCG (known parameters)
2. **Statistical Testing Overhead**: Mitigation: Use pre-built libraries (SciPy)
3. **Time Constraints**: Mitigation: Focus on LCG; skip Mersenne Twister if needed

### Ethical Risks
- All attacks are performed on **self-hosted** systems
- No real user data involved
- Code includes warnings against unauthorized testing

## Success Criteria

### Minimum Viable Project
- ✅ Working vulnerable backend
- ✅ Successful state recovery for LCG
- ✅ Demonstration of token prediction
- ✅ Basic secure implementation

### Full Credit
- ✅ All of the above, plus:
- ✅ Statistical analysis with visualizations
- ✅ Comparative NIST testing
- ✅ Comprehensive documentation
- ✅ Attack automation scripts

## Timeline

| Day | Phase | Deliverable |
|-----|-------|-------------|
| 1-2 | Environment Setup | Vulnerable backend running |
| 3-4 | Attack Development | State recovery script working |
| 5-6 | Defense & Analysis | Secure backend + test results |
| 7 | Documentation | Final report complete |

## Conclusion

This project strikes an optimal balance between:
- **Theoretical depth** (mathematical analysis of PRNGs)
- **Practical skills** (building web apps, writing exploits)
- **Real-world relevance** (actual CVEs and production vulnerabilities)

By the end, I will have demonstrated why every risk control system must use cryptographically secure randomness, backed by both theoretical analysis and empirical evidence.

---

**Approval Requested**: Is this project scope appropriate for a one-week assignment?

**Estimated Workload**: 35-40 hours
- Coding: 20 hours
- Analysis: 10 hours
- Documentation: 10 hours
