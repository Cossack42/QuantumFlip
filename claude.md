/# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

QuantumRandom is a deliberately absurd implementation that uses real IBM Quantum computers to perform coin flips. This is intentionally wasteful performance art - burning actual quantum computing resources for something that could be done with `random.choice()`.

**Critical Constraint: MUST use real quantum hardware, not simulators.**

## Setup Requirements

### Dependencies
```bash
pip install qiskit qiskit-ibm-runtime python-dotenv
```

### IBM Quantum Account Setup
- Create account at https://quantum-computing.ibm.com/
- Get API token from IBM Quantum dashboard
- Set environment variable: `IBM_QUANTUM_TOKEN=your_token_here`
- Create `.env` file with the token

### Quantum Resource Constraints
- 10 minutes of quantum runtime per month (free tier)
- One full demo consumes ~8-10 minutes
- Additional usage incurs real costs (~$0.08/second)
- Always use real quantum backends, never simulators

## Architecture

### Core Components

#### QuantumCoinFlipper
- Connects to least busy real quantum computer
- Creates single-qubit Hadamard circuit for coin flip
- Executes on actual IBM quantum hardware

#### QuantumCreditManager  
- Monitors IBM Quantum usage in real-time
- Warns when approaching monthly quota limits
- Calculates costs for quantum operations

#### QuantumDemo
- Manages demo sessions with quota awareness
- Implements emergency fallback to classical random
- Tracks number of demos performed

### Key Implementation Requirements

1. **Real Hardware Only**: Must use `simulator=False` when selecting backends
2. **Quota Monitoring**: Check credits before each operation
3. **Wasteful Validation**: Run 10,000 shots for "statistical validation"
4. **Cost Transparency**: Display real costs and quota usage
5. **Emergency Fallback**: Switch to `random.choice()` when quota exhausted

## Development Commands

### Environment Setup
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Running the Application
```bash
python main.py  # Single coin flip
python demo.py  # Full demo with validation
```

### Testing
```bash
python -m pytest tests/  # Run test suite
python test_quantum_connection.py  # Test IBM connection
```

## Configuration

### Environment Variables
- `IBM_QUANTUM_TOKEN`: Required IBM Quantum API token
- `QUANTUM_BACKEND`: Optional specific backend name
- `MAX_SHOTS`: Validation shots (default: 10000)
- `QUOTA_WARNING_THRESHOLD`: Warning at N seconds used (default: 500)

### Quantum Configuration Defaults
- Optimization level: 3 (hardware optimized)
- Resilience level: 1 (error mitigation)
- Shots per validation: 10,000
- Emergency stop threshold: 590 seconds

## Demo Behavior

### What Judges Will See
1. Real IBM Quantum dashboard showing usage spike
2. Actual quantum circuits executing on hardware
3. Queue times (30+ seconds)
4. Real quantum noise in results (not exactly 50/50)
5. Quantum credits depleting in real-time
6. Cost calculations and quota warnings

### Performance Art Aspects
- Deliberately wasteful resource usage
- Real costs for trivial operations
- Quantum computer solving problems random.choice() could handle
- Educational demonstration of quantum computing accessibility vs. practicality

## Emergency Procedures

### Quota Exhaustion
When monthly quota is consumed:
1. Display "QUANTUM EMERGENCY" warning
2. Show actual costs incurred
3. Fallback to classical pseudorandom
4. Continue demo without quantum hardware

### Connection Failures
- Retry with different quantum backend
- Fallback to simulator only if all hardware unavailable
- Log quantum service status and queue information

## File Structure
```
QuantumRandom/
├── main.py              # Main application entry
├── quantum_flipper.py   # Core quantum coin flip logic
├── credit_manager.py    # Quota and cost tracking
├── demo.py             # Demo orchestration
├── config.py           # Configuration management
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (gitignored)
└── tests/             # Test suite
```

## Important Notes

- This project intentionally wastes expensive quantum resources
- Real money is at stake beyond the free tier limits
- Educational value comes from demonstrating quantum accessibility
- The quantum result is statistically indistinguishable from classical random
- Always check quota before operations to avoid surprise charges
## Sessions System Behaviors

@CLAUDE.sessions.md
