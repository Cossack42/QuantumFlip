# 🪙 Quantum Coin Flipper - Hackathon Setup Guide

A hilariously over-engineered coin flipper that uses IBM Quantum computers for "true" randomness.

## 🚀 Quick Setup (5-Minute Version)

### 1. Install Dependencies
```bash
pip install flask qiskit qiskit-ibm-runtime
```

### 2. Get IBM Quantum Access
1. Sign up at [quantum-computing.ibm.com](https://quantum-computing.ibm.com/)
2. Go to Account → API Token
3. Copy your token

### 3. Set Environment Variables
```bash
export IBM_QUANTUM_TOKEN="your_token_here"
export DEMO_MODE="true"  # Use this for safe testing
```

### 4. Save Files
- Save the HTML as `index.html`
- Save the Python code as `app.py`

### 5. Run
```bash
python app.py
```

Open http://localhost:5000 and flip quantum coins! 🎯

## 📁 File Structure
```
quantum-coin-flipper/
├── app.py              # Flask backend with quantum logic
├── index.html          # Complete frontend (HTML/CSS/JS)
├── requirements.txt    # Python dependencies
├── .env.example       # Environment variables template
└── README.md          # This file
```

## ⚙️ Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `IBM_QUANTUM_TOKEN` | None | Your IBM Quantum API token |
| `DEMO_MODE` | `true` | Safe mode with limited quantum usage |

## 🎮 Demo Mode vs Production Mode

### Demo Mode (`DEMO_MODE=true`)
- ✅ Safe for testing/demos
- Uses only 10 quantum shots per flip
- Minimal credit consumption
- Perfect for hackathon presentations

### Production Mode (`DEMO_MODE=false`)
- ⚠️ Higher credit usage
- Uses 1000+ shots for "better" randomness
- Only use if you want to burn quantum credits for the joke

## 🧪 API Endpoints

### `POST /flip`
Flip the quantum coin
```json
{
  "result": "heads",
  "quantum": true,
  "backend": "ibm_q_sydney",
  "shots": 10,
  "credits_used": 0.0021,
  "execution_time": 2.3
}
```

### `GET /status`
Check quantum system status
```json
{
  "quantum_available": true,
  "backend": "ibm_q_sydney",
  "demo_mode": true,
  "backend_status": true,
  "pending_jobs": 5
}
```

### `GET /credits`
Check credit usage
```json
{
  "credits_used": 0.0084,
  "estimated_cost_usd": 0.013,
  "demo_mode": true
}
```

## 🎭 The Joke Explained

This app uses actual IBM quantum computers to flip a digital coin - something that could be done with `random.choice(['heads', 'tails'])`. The humor comes from:

1. **Massive Over-Engineering**: Using cutting-edge quantum computers for a trivial task
2. **Real Cost**: Each flip costs actual money (quantum computer time)
3. **Waiting**: Real quantum computers have queues, so you wait for a coin flip
4. **Complexity**: 200+ lines of code for a binary choice

## 🛠️ Troubleshooting

### "Quantum service not available"
- Check your IBM_QUANTUM_TOKEN
- Verify you have IBM Quantum account access
- Try DEMO_MODE=true for local testing

### "Backend not found"
- IBM backends change frequently
- The app auto-selects the least busy backend
- Check IBM Quantum dashboard for available systems

### Frontend not loading
- Make sure `index.html` is in the same directory as `app.py`
- Check Flask is running on port 5000
- Try http://127.0.0.1:5000 instead

## 🎯 Hackathon Presentation Tips

1. **Start with the punchline**: "I built a $50 coin flip"
2. **Show the IBM dashboard**: Prove you're using real quantum computers
3. **Demo the loading states**: The dramatic quantum processing animations
4. **Reveal the credits**: Show actual money being spent
5. **Compare to classical**: `random.choice()` would work perfectly fine

## 📊 Credit Usage Estimates

| Action | Shots | Credits | USD Cost* |
|--------|-------|---------|-----------|
| Demo flip | 10 | ~0.002 | ~$0.003 |
| Production flip | 1000 | ~0.2 | ~$0.32 |
| Hackathon demo (10 flips) | 100 | ~0.02 | ~$0.03 |

*Estimates based on IBM Quantum pricing, actual costs may vary

## 🏆 Hackathon Success Criteria

- ✅ Makes people laugh at the absurdity
- ✅ Actually uses real quantum computers
- ✅ Looks polished and intentionally retro
- ✅ Costs more than a physical coin
- ✅ Takes longer than flipping a real coin
- ✅ Uses more electricity than flipping a real coin

## 🎨 Design Features

- **Retro 8-bit aesthetic** with CRT scanlines
- **Quantum status HUD** showing fake terminal output
- **Glitch effects** during quantum processing
- **Satisfying coin flip animation** with physics
- **Responsive design** works on mobile/desktop
- **Authentic pixel fonts** (Press Start 2P)

Perfect for demonstrating that sometimes the best solution is hilariously over-engineered! 🎭

---

*"Why flip a coin when you can collapse a wave function?"*