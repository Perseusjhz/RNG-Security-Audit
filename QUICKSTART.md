# Quick Start Guide

Get the project running in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Terminal/Command Prompt

## Installation

### 1. Install Dependencies

```bash
cd RNG-Security-Audit
pip install -r requirements.txt
```

**Expected output**: Successfully installed Flask, requests, numpy, scipy, matplotlib, z3-solver

### 2. Verify Installation

```bash
python -c "import flask, z3, scipy; print('✓ All dependencies installed')"
```

## Running the Full Attack Demo

### Option 1: Automated Full Demo (Recommended)

Create and run this script:

```bash
# Create demo script
cat > run_full_demo.sh << 'EOF'
#!/bin/bash

echo "========================================"
echo " RNG SECURITY AUDIT - FULL DEMO"
echo "========================================"

# Start vulnerable backend in background
cd vulnerable-backend
python app.py &
VULNERABLE_PID=$!
cd ..

# Wait for server to start
sleep 3

# Run attack sequence
echo ""
echo "[+] Step 1: Collecting tokens..."
cd attack-tools
python token_collector.py

echo ""
echo "[+] Step 2: Recovering RNG state..."
python state_recovery.py

echo ""
echo "[+] Step 3: Predicting and exploiting..."
echo "1" | python predictor.py  # Auto-select option 1

# Statistical analysis
echo ""
echo "[+] Step 4: Statistical analysis..."
cd ../statistical-analysis
python randomness_tests.py

echo ""
echo "[+] Step 5: Generating charts..."
python comparison_charts.py

# Cleanup
kill $VULNERABLE_PID

echo ""
echo "========================================"
echo " DEMO COMPLETE!"
echo "========================================"
echo ""
echo "Results saved to: results/"
echo "- collected_tokens.json"
echo "- state_recovery_results.json"
echo "- exploitation_results.json"
echo "- statistical_analysis.json"
echo "- *.png (visualization charts)"
EOF

chmod +x run_full_demo.sh
./run_full_demo.sh
```

### Option 2: Manual Step-by-Step

**Terminal 1** - Start vulnerable backend:
```bash
cd vulnerable-backend
python app.py
```

**Terminal 2** - Run attacks:
```bash
cd attack-tools

# Collect tokens
python token_collector.py

# Recover state
python state_recovery.py

# Exploit system
python predictor.py
```

**Terminal 3** - Analysis:
```bash
cd statistical-analysis

# Statistical tests
python randomness_tests.py

# Generate charts
python comparison_charts.py
```

## Testing the Secure Backend

```bash
# Terminal 1
cd secure-backend
python app.py

# Terminal 2
cd attack-tools
# Modify predictor.py to target port 5001
# Attack should fail with 0% success rate
```

## Quick API Tests

### Test Vulnerable Backend

```bash
# Get server info
curl http://127.0.0.1:5000/server-info

# Login
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"password123"}'

# Get tokens (debug endpoint)
curl http://127.0.0.1:5000/tokens?limit=5
```

### Test Secure Backend

```bash
# Login (secure)
curl -X POST http://127.0.0.1:5001/login \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"password123"}'

# Security info
curl http://127.0.0.1:5001/security-info
```

## Project Structure Overview

```
RNG-Security-Audit/
├── vulnerable-backend/       # Weak LCG system
│   ├── app.py               # Flask API
│   └── weak_rng.py          # LCG implementation
├── attack-tools/            # Attack scripts
│   ├── token_collector.py   # Gather tokens
│   ├── state_recovery.py    # Recover state
│   └── predictor.py         # Exploit
├── secure-backend/          # CSPRNG system
│   └── app.py              # Secure implementation
├── statistical-analysis/    # Analysis tools
│   ├── randomness_tests.py  # Statistical tests
│   └── comparison_charts.py # Visualizations
├── docs/                    # Documentation
│   ├── proposal.md
│   ├── methodology.md
│   ├── attack_demo.md
│   └── final_report.md
└── results/                 # Generated outputs
```

## Expected Results

### Attack Success Metrics
- ✓ State recovery: <1 second
- ✓ Prediction accuracy: 100%
- ✓ Session hijacking: Success

### Statistical Analysis
- Weak LCG: 80% test pass rate (but still predictable!)
- Secure CSPRNG: 100% test pass rate (and unpredictable)

### Visualizations
- 4 PNG charts comparing weak vs. secure
- Distribution histograms
- Statistical test results
- Security comparison

## Troubleshooting

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "Address already in use"
```bash
# Kill existing Flask process
pkill -f "python app.py"
```

### "No such file or directory: collected_tokens.json"
```bash
# Run token collector first
cd attack-tools
python token_collector.py
```

### "Z3 solver failed"
```bash
# Z3 is optional, Method 1 should work
# Or reinstall: pip install --upgrade z3-solver
```

## Next Steps

1. ✓ Read `docs/attack_demo.md` for detailed walkthrough
2. ✓ Review `docs/methodology.md` for technical details
3. ✓ Check `docs/final_report.md` for complete analysis
4. ✓ Examine generated charts in `results/`

## Learning Objectives Checklist

After running this demo, you should understand:

- [ ] Difference between statistical randomness and cryptographic security
- [ ] How LCG works and why it's predictable
- [ ] State recovery techniques
- [ ] Real-world impact of weak RNGs
- [ ] How to implement secure alternatives
- [ ] Statistical testing methods

## Clean Up

```bash
# Remove generated files
rm -rf results/*.json results/*.png

# Stop all Flask servers
pkill -f "python app.py"
```

## Questions?

Check the documentation:
- `README.md` - Project overview
- `docs/` - Detailed documentation
- `attack_demo.md` - Step-by-step guide

---

**Estimated Time**: 15-30 minutes for full demo

**Difficulty**: Intermediate Python

**Prerequisites**: Basic understanding of HTTP, session management, and Python

**Educational Use Only**: Never use these techniques on systems you don't own!
