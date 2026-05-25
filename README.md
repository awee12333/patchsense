# PatchSense

**AI-powered patch notes analyzer for GameFi meta shifts**

PatchSense uses a multi-agent pipeline to transform game balance patches into actionable intelligence for competitive players, guilds, analysts, and market makers.

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    PatchSense Pipeline                    │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  Stage 1: Patch Parser [deterministic]                   │
│     └── Structures raw patch notes into typed data       │
│                                                          │
│  Stage 2: (parallel via asyncio.gather)                  │
│     ├── Meta Predictor [mimo-v2.5]                       │
│     │   └── Predicts tier shifts and pick rate changes   │
│     └── Impact Scorer [mimo-v2.5]                        │
│         └── Scores economic and gameplay impact          │
│                                                          │
│  Stage 3: Winner Picker [mimo-v2.5pro]                   │
│     └── Identifies biggest winners/losers from patch     │
│                                                          │
│  Stage 4: Patch Reporter [mimo-v2.5]                     │
│     └── Synthesizes final actionable report              │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## Tech Stack

- **Backend:** FastAPI (Python 3.11)
- **AI Layer:** MiMo API (mimo-v2.5, mimo-v2.5pro)
- **CLI:** Click
- **Frontend:** Static HTML dashboard (dark navy + violet GameFi theme)
- **Testing:** pytest + pytest-asyncio

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the API server
uvicorn backend.app:app --reload --port 8000

# Run CLI demo
python -m cli.main demo

# Run tests
pytest tests/ -v
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check and service info |
| `/api/health` | GET | Health status |
| `/api/analyze` | POST | Run full pipeline on custom data |
| `/api/analyze/demo` | GET | Run pipeline on sample data |
| `/api/sample-data` | GET | Get sample patch data |
| `/api/agents` | GET | List pipeline agents |
| `/dashboard` | GET | Serve demo dashboard |

## CLI Commands

```bash
patchsense analyze              # Analyze sample data (text output)
patchsense analyze -f json      # JSON output
patchsense analyze -i data.json # Custom input
patchsense report               # Generate full report
patchsense demo                 # Interactive demo with pipeline visualization
```

## Agent Details

| Agent | Model | Role | Stage |
|-------|-------|------|-------|
| Patch Parser | deterministic | Structure raw patch notes | 1 |
| Meta Predictor | mimo-v2.5 | Predict tier/meta shifts | 2 (parallel) |
| Impact Scorer | mimo-v2.5 | Score economic impact | 2 (parallel) |
| Winner Picker | mimo-v2.5pro | Identify winners/losers | 3 |
| Patch Reporter | mimo-v2.5 | Synthesize final report | 4 |

## Multi-Agent Orchestration

The pipeline uses `asyncio.gather()` to run Meta Predictor and Impact Scorer in parallel (Stage 2), demonstrating real concurrent agent execution. Winner Picker (Stage 3) depends on both parallel results, and Patch Reporter (Stage 4) synthesizes all outputs.

**Estimated token consumption:** ~6M tokens/day at production scale.

## Grant Narrative

PatchSense demonstrates a production-grade multi-agent GameFi workflow:

1. **Real utility** — Players and guilds need fast, accurate patch interpretation
2. **Multi-agent orchestration** — 5 specialized agents with parallel execution
3. **MiMo API integration** — Uses mimo-v2.5 for analysis and mimo-v2.5pro for strategic reasoning
4. **Measurable metrics** — Meta shift accuracy, time-to-digest, asset prediction
5. **Visual outputs** — Dark GameFi dashboard with pipeline visualization
6. **Scalable architecture** — FastAPI + async pipeline handles concurrent requests

This is not a chatbot wrapper. It's a structured intelligence pipeline that turns fragmented game data into actionable decisions with clear agent responsibilities and measurable outcomes.

## Project Structure

```
patchsense/
├── backend/
│   ├── app.py              # FastAPI application
│   ├── models/
│   │   └── schemas.py      # Pydantic data models
│   └── services/
│       └── pipeline.py     # Multi-agent pipeline
├── cli/
│   └── main.py             # Click CLI interface
├── tests/
│   └── test_pipeline.py    # 16 tests (agents + API)
├── data/
│   └── sample_data.json    # Sample patch notes
├── demo.html               # Static GameFi dashboard
├── requirements.txt        # Python dependencies
├── PRD.md                  # Product requirements
└── README.md               # This file
```

## License

MIT
