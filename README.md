# RNG Security Audit Project

**Course**: SC6104 - Risk Control Systems
**Project**: Predictability Analysis of Pseudo-Random Number Generators in Session Management

## Project Overview

This project demonstrates critical vulnerabilities in risk control systems that rely on weak Pseudo-Random Number Generators (PRNGs). Through practical implementation and cryptanalysis, we expose how predictable randomness can lead to complete system compromise.

## 🎯 Objectives

1. **Simulate** a vulnerable session management system using weak PRNG
2. **Analyze** the mathematical weaknesses of Linear Congruential Generators (LCG)
3. **Exploit** the system through state recovery attacks
4. **Demonstrate** account takeover via token prediction
5. **Remediate** with cryptographically secure alternatives

## 📁 Project Structure

```
RNG-Security-Audit/
├── vulnerable-backend/      # Flawed session management system
├── attack-tools/            # State recovery and prediction scripts
├── secure-backend/          # Patched secure implementation
├── statistical-analysis/    # Randomness testing and visualization
├── docs/                    # Methodology and reports
└── results/                 # Attack outputs and graphs
```

## 🚀 Quick Start

### Phase 1: Run Vulnerable Backend
```bash
cd vulnerable_backend
pip install -r requirements.txt
python app.py
```

### Phase 2: Execute Attack
```bash
cd attack-tools
python token_collector.py  # Collect session tokens
python state_recovery.py   # Recover internal state
python predictor.py        # Predict future tokens
```

### Phase 3: Verify Secure Backend
```bash
cd secure-backend
python app.py
# Run attack tools again - should fail
```

## 🛠️ Technical Stack

- **Backend**: Python Flask
- **Attack**: Z3 Solver, NumPy
- **Analysis**: Matplotlib, SciPy, NIST Statistical Test Suite
- **Crypto**: Python `secrets` module (CSPRNG)

## 📊 Key Findings

| Metric | Weak PRNG (LCG) | Secure PRNG (CSPRNG) |
|--------|-----------------|----------------------|
| Prediction Success Rate | **100%** after 10 samples | 0% |
| State Recovery Time | <1 second | Infeasible |
| Statistical Randomness | FAIL (NIST tests) | PASS |

## 🔒 Security Impact

**Attack Scenario**: An attacker observing 10-50 session tokens can:
- Predict all future tokens with 100% accuracy
- Hijack any user session
- Bypass CSRF protection
- Forge password reset links
- Compromise MFA systems

## 📝 Reports

- [Proposal](docs/proposal.md)
- [Methodology](docs/methodology.md)
- [Attack Demo](docs/attack_demo.md)
- [Final Report](docs/final_report.md)

## 🎓 Learning Outcomes

1. Understand the difference between statistical randomness and unpredictability
2. Master PRNG state recovery techniques
3. Implement cryptographic attacks using mathematical solvers
4. Apply secure coding practices in risk control systems

## ⚖️ Ethical Considerations

This project is for **educational purposes only**. All attacks are performed on self-hosted systems. Do not use these techniques against systems you don't own or have explicit permission to test.

## 👨‍💻 Author

SC6104 Course Project - 2026

## 📚 References

- NIST SP 800-90A: Recommendation for Random Number Generation
- Schneier, B. "Applied Cryptography"
- OWASP: Insufficient Randomness
- CVE-2008-0166 (Debian OpenSSL RNG Vulnerability)
