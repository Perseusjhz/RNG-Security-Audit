# RNG Security Audit - Project Structure

## Complete File Listing

```
RNG-Security-Audit/
│
├── README.md                          # Project overview
├── QUICKSTART.md                      # Quick start guide
├── LICENSE                            # MIT License (Educational Use)
├── PROJECT_STRUCTURE.md              # This file
├── requirements.txt                   # Main dependencies
├── .gitignore                        # Git ignore rules
├── test_basic.py                     # Basic verification tests
│
├── vulnerable-backend/               # Phase 1: Vulnerable System
│   ├── app.py                       # Flask API with weak RNG
│   ├── weak_rng.py                  # LCG implementation
│   └── requirements.txt             # Backend dependencies
│
├── attack-tools/                     # Phase 2-3: Attack Implementation
│   ├── token_collector.py           # Collect tokens from vulnerable API
│   ├── state_recovery.py            # Recover RNG internal state
│   ├── predictor.py                 # Predict future tokens & exploit
│   └── requirements.txt             # Attack tools dependencies
│
├── secure-backend/                   # Phase 4: Secure Implementation
│   └── app.py                       # Flask API with CSPRNG
│
├── statistical-analysis/             # Phase 5: Analysis & Comparison
│   ├── randomness_tests.py          # Statistical tests (NIST-based)
│   ├── comparison_charts.py         # Visualization generation
│   └── requirements.txt             # Analysis dependencies
│
├── docs/                            # Documentation
│   ├── proposal.md                  # Project proposal
│   ├── methodology.md               # Detailed methodology
│   ├── attack_demo.md               # Step-by-step attack guide
│   └── final_report.md              # Complete final report
│
└── results/                         # Generated Outputs
    └── .gitkeep                     # Placeholder for results directory

    (Files generated during execution:)
    ├── collected_tokens.json         # Collected tokens
    ├── state_recovery_results.json   # Recovered state & predictions
    ├── exploitation_results.json     # Attack results
    ├── statistical_analysis.json     # Statistical test results
    ├── byte_distribution.png         # Visualization
    ├── statistical_tests_comparison.png
    ├── security_comparison.png
    └── attack_success_rate.png
```

## File Descriptions

### Core Project Files

| File | Purpose | Lines |
|------|---------|-------|
| `README.md` | Project overview, objectives, quick start | ~150 |
| `QUICKSTART.md` | 5-minute setup guide | ~200 |
| `LICENSE` | Educational use license | ~50 |
| `requirements.txt` | Python dependencies | ~15 |
| `test_basic.py` | Basic verification tests | ~150 |

### Vulnerable Backend (Phase 1)

| File | Purpose | Lines |
|------|---------|-------|
| `weak_rng.py` | Linear Congruential Generator implementation | ~150 |
| `app.py` | Flask API with vulnerable session management | ~350 |

**Key Features**:
- Custom LCG with known parameters (a=1664525, c=1013904223, m=2^32)
- Time-based seeding (`int(time.time())`)
- Session token generation using weak RNG
- Debug endpoints exposing server information

### Attack Tools (Phase 2-3)

| File | Purpose | Lines |
|------|---------|-------|
| `token_collector.py` | Collect session tokens via API | ~200 |
| `state_recovery.py` | Mathematical cryptanalysis & state recovery | ~250 |
| `predictor.py` | Token prediction & exploitation | ~250 |

**Key Features**:
- Automated token collection (create users, gather tokens)
- State recovery using mathematical analysis
- Z3 SMT solver integration (optional)
- Session hijacking demonstration
- Interactive exploitation interface

### Secure Backend (Phase 4)

| File | Purpose | Lines |
|------|---------|-------|
| `app.py` | Secure implementation using CSPRNG | ~300 |

**Key Features**:
- Python `secrets` module (CSPRNG)
- 256-bit entropy tokens
- Token expiration (1 hour)
- Rate limiting (10 req/min)
- Secure session storage

### Statistical Analysis (Phase 5)

| File | Purpose | Lines |
|------|---------|-------|
| `randomness_tests.py` | NIST-based statistical tests | ~350 |
| `comparison_charts.py` | Visualization generation | ~250 |

**Key Features**:
- Frequency (Monobit) Test
- Runs Test
- Serial Test (2-bit patterns)
- Chi-Square Test
- Kolmogorov-Smirnov Test
- Matplotlib visualizations

### Documentation

| File | Purpose | Pages |
|------|---------|-------|
| `proposal.md` | Project proposal with timeline | ~8 |
| `methodology.md` | Detailed technical methodology | ~12 |
| `attack_demo.md` | Complete attack walkthrough | ~10 |
| `final_report.md` | Comprehensive final report | ~20 |

## Technology Stack

### Backend
- **Language**: Python 3.8+
- **Framework**: Flask 3.0
- **CORS**: flask-cors 4.0

### Attack & Analysis
- **HTTP**: requests 2.31
- **Math**: numpy 1.26, scipy 1.11
- **Visualization**: matplotlib 3.8
- **Solver**: z3-solver 4.12 (optional)

### Development
- **Testing**: Built-in unittest
- **Linting**: (optional) pylint, black
- **Version Control**: Git

## Code Statistics

```
Total Lines of Code: ~2,500
- Python: ~2,300 lines
- Markdown: ~200 lines
- Config: ~50 lines

Total Files: 24
- Python scripts: 10
- Documentation: 7
- Configuration: 7

Total Documentation: ~50 pages
```

## Execution Flow

```
1. START
   ↓
2. Launch vulnerable-backend/app.py
   ↓
3. Run attack-tools/token_collector.py
   → Generates: results/collected_tokens.json
   ↓
4. Run attack-tools/state_recovery.py
   → Generates: results/state_recovery_results.json
   ↓
5. Run attack-tools/predictor.py
   → Generates: results/exploitation_results.json
   ↓
6. Run statistical-analysis/randomness_tests.py
   → Generates: results/statistical_analysis.json
   ↓
7. Run statistical-analysis/comparison_charts.py
   → Generates: 4 PNG visualization files
   ↓
8. COMPLETE
```

## Key Algorithms

### 1. Linear Congruential Generator (LCG)
```python
X(n+1) = (a * X(n) + c) mod m
where a=1664525, c=1013904223, m=2^32
```

### 2. State Recovery
```python
Given: X1, X2 (consecutive outputs)
Verify: X2 == (a * X1 + c) mod m
If true: X1 is the internal state
```

### 3. Token Prediction
```python
def predict(state, count):
    for i in range(count):
        state = (a * state + c) mod m
        yield state_to_token(state)
```

## Dependencies Graph

```
Flask ──┬─→ vulnerable-backend/app.py
        └─→ secure-backend/app.py

requests ──→ attack-tools/token_collector.py
           └→ attack-tools/predictor.py

z3-solver ──→ attack-tools/state_recovery.py (optional)

numpy ──┬─→ statistical-analysis/randomness_tests.py
        └─→ statistical-analysis/comparison_charts.py

scipy ──→ statistical-analysis/randomness_tests.py

matplotlib ──→ statistical-analysis/comparison_charts.py
```

## Learning Path

For students using this project:

1. **Week 1 (Theory)**:
   - Read `docs/proposal.md`
   - Understand LCG algorithm
   - Study `vulnerable-backend/weak_rng.py`

2. **Week 2 (Attack)**:
   - Follow `docs/attack_demo.md`
   - Run attack tools
   - Analyze state recovery algorithm

3. **Week 3 (Defense)**:
   - Compare secure-backend implementation
   - Run statistical tests
   - Generate visualizations

4. **Week 4 (Reporting)**:
   - Review `docs/final_report.md`
   - Analyze results
   - Prepare presentation

## Performance Metrics

| Operation | Time | Resource |
|-----------|------|----------|
| Backend startup | <2s | ~50MB RAM |
| Token collection (20) | ~2s | Negligible |
| State recovery | <1s | ~100MB RAM |
| Token prediction | <0.1s | Negligible |
| Statistical tests | ~5s | ~200MB RAM |
| Chart generation | ~10s | ~300MB RAM |

## Security Warnings

⚠️ **CRITICAL**: This project contains INTENTIONALLY VULNERABLE code.

- ✗ Never use `weak_rng.py` in production
- ✗ Never use time-based seeding for crypto
- ✓ Always use `secrets` module for tokens
- ✓ Test only on systems you own

## Future Enhancements

Possible extensions:

1. **Additional RNG types**:
   - Mersenne Twister attack
   - Java `Random` exploitation
   - PHP `mt_rand()` prediction

2. **Real-world testing**:
   - Analyze actual web apps (with permission)
   - Bug bounty submissions
   - CVE research

3. **Advanced analysis**:
   - Full NIST SP 800-22 test suite
   - Hardware RNG comparison
   - Entropy source analysis

4. **Automation**:
   - Automated vulnerability scanner
   - CI/CD integration
   - Burp Suite plugin

## Contributing

This is an educational project. To contribute:

1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Update documentation
5. Submit pull request

## Contact & Support

- **Course**: SC6104 - Risk Control Systems
- **Institution**: NTU (Nanyang Technological University)
- **Year**: 2026

For questions about this project, refer to the documentation in `docs/`.

---

**Last Updated**: February 7, 2026
**Version**: 1.0
**Status**: Complete ✓
