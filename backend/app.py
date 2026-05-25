"""PatchSense FastAPI backend application."""
import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse

from backend.models.schemas import PipelineResponse, PatchInput
from backend.services.pipeline import run_pipeline, load_sample_data, parse_patch_input

app = FastAPI(
    title="PatchSense API",
    description="AI-powered patch notes analyzer for GameFi meta shifts",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check and API info."""
    return {
        "service": "PatchSense",
        "version": "1.0.0",
        "status": "operational",
        "agents": [
            "Patch Parser (deterministic)",
            "Meta Predictor (mimo-v2.5)",
            "Impact Scorer (mimo-v2.5)",
            "Winner Picker (mimo-v2.5pro)",
            "Patch Reporter (mimo-v2.5)"
        ]
    }


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy", "service": "patchsense"}


@app.post("/api/analyze", response_model=PipelineResponse)
async def analyze_patch(data: dict = None):
    """Run the full multi-agent analysis pipeline on patch data."""
    try:
        result = await run_pipeline(data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analyze/demo", response_model=PipelineResponse)
async def analyze_demo():
    """Run analysis on sample data for demo purposes."""
    try:
        result = await run_pipeline()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sample-data")
async def get_sample_data():
    """Return the sample patch data."""
    return load_sample_data()


@app.get("/api/agents")
async def list_agents():
    """List all agents in the pipeline."""
    return {
        "agents": [
            {
                "name": "Patch Parser",
                "model": "deterministic",
                "role": "Structures and categorizes raw patch notes",
                "stage": 1
            },
            {
                "name": "Meta Predictor",
                "model": "mimo-v2.5",
                "role": "Predicts tier shifts and pick rate changes",
                "stage": 2
            },
            {
                "name": "Impact Scorer",
                "model": "mimo-v2.5",
                "role": "Scores economic and gameplay impact",
                "stage": 2
            },
            {
                "name": "Winner Picker",
                "model": "mimo-v2.5pro",
                "role": "Identifies biggest winners and losers from patch",
                "stage": 3
            },
            {
                "name": "Patch Reporter",
                "model": "mimo-v2.5",
                "role": "Synthesizes final actionable report",
                "stage": 4
            }
        ],
        "parallel_stages": [2],
        "total_stages": 4
    }


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """Serve the demo dashboard."""
    demo_path = Path(__file__).parent / "demo.html"
    if demo_path.exists():
        return demo_path.read_text()
    return "<h1>PatchSense Dashboard</h1><p>demo.html not found</p>"
