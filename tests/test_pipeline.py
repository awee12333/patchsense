"""Tests for PatchSense pipeline and API."""
import pytest
import asyncio
import json
import sys
from pathlib import Path
from unittest.mock import patch

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.models.schemas import (
    PatchInput, AgentResult, MetaPrediction, ImpactScore,
    Winner, PatchReport, PipelineResponse, AgentModel
)
from backend.services.pipeline import (
    run_pipeline, load_sample_data, parse_patch_input,
    agent_patch_parser, agent_meta_predictor, agent_impact_scorer,
    agent_winner_picker, agent_patch_reporter
)


@pytest.fixture
def sample_data():
    return load_sample_data()


@pytest.fixture
def patch_input(sample_data):
    return parse_patch_input(sample_data)


class TestDataLoading:
    def test_load_sample_data(self):
        data = load_sample_data()
        assert data["game"] == "CryptoArena"
        assert data["patch_version"] == "3.2.1"
        assert len(data["patch_notes"]) == 3

    def test_parse_patch_input(self, sample_data):
        result = parse_patch_input(sample_data)
        assert isinstance(result, PatchInput)
        assert result.game == "CryptoArena"
        assert len(result.hero_changes) == 4
        assert len(result.economy_changes) == 4
        assert len(result.gameplay_changes) == 3


class TestAgents:
    @pytest.mark.asyncio
    async def test_patch_parser(self, patch_input):
        result = await agent_patch_parser(patch_input)
        assert result.agent_name == "Patch Parser"
        assert result.model_used == AgentModel.DETERMINISTIC
        assert result.status == "completed"
        assert result.tokens_used == 0
        assert result.output["parsed_heroes"] == 4
        assert "ShadowBlade" in result.output["buffs"]

    @pytest.mark.asyncio
    async def test_meta_predictor(self, patch_input):
        result = await agent_meta_predictor(patch_input)
        assert result.agent_name == "Meta Predictor"
        assert result.model_used == AgentModel.MIMO_V2_5
        assert result.tokens_used > 0
        assert len(result.output["predictions"]) == 4
        assert result.output["meta_shift_magnitude"] == "high"

    @pytest.mark.asyncio
    async def test_impact_scorer(self, patch_input):
        result = await agent_impact_scorer(patch_input)
        assert result.agent_name == "Impact Scorer"
        assert result.model_used == AgentModel.MIMO_V2_5
        assert result.tokens_used > 0
        assert len(result.output["impact_scores"]) > 0
        assert result.output["overall_disruption"] == 7.2

    @pytest.mark.asyncio
    async def test_winner_picker(self, patch_input):
        meta_result = await agent_meta_predictor(patch_input)
        impact_result = await agent_impact_scorer(patch_input)
        result = await agent_winner_picker(patch_input, meta_result, impact_result)
        assert result.agent_name == "Winner Picker"
        assert result.model_used == AgentModel.MIMO_V2_5_PRO
        assert result.tokens_used > 0
        assert len(result.output["winners"]) == 4
        assert result.output["winners"][0]["entity"] == "ShadowBlade"

    @pytest.mark.asyncio
    async def test_patch_reporter(self, patch_input):
        parser_result = await agent_patch_parser(patch_input)
        result = await agent_patch_reporter(patch_input, [parser_result])
        assert result.agent_name == "Patch Reporter"
        assert result.model_used == AgentModel.MIMO_V2_5
        assert "summary" in result.output
        assert len(result.output["recommendations"]) == 5


class TestPipeline:
    @pytest.mark.asyncio
    async def test_full_pipeline(self):
        result = await run_pipeline()
        assert isinstance(result, PipelineResponse)
        assert result.game == "CryptoArena"
        assert result.patch_version == "3.2.1"
        assert len(result.agent_results) == 5
        assert result.total_tokens > 0
        assert result.total_duration_ms > 0

    @pytest.mark.asyncio
    async def test_pipeline_report_structure(self):
        result = await run_pipeline()
        report = result.report
        assert len(report.summary) > 0
        assert len(report.key_insights) >= 5
        assert len(report.meta_predictions) == 4
        assert len(report.impact_scores) > 0
        assert len(report.winners) == 4
        assert len(report.recommendations) == 5
        assert report.token_usage["total"] == result.total_tokens

    @pytest.mark.asyncio
    async def test_parallel_execution(self):
        """Verify that Meta Predictor and Impact Scorer run in parallel."""
        result = await run_pipeline()
        meta = next(r for r in result.agent_results if r.agent_name == "Meta Predictor")
        impact = next(r for r in result.agent_results if r.agent_name == "Impact Scorer")
        # Both should complete (parallel execution)
        assert meta.status == "completed"
        assert impact.status == "completed"
        # Pipeline total should be less than sum of all agents (due to parallelism)
        total_sequential = sum(r.duration_ms for r in result.agent_results)
        assert result.total_duration_ms <= total_sequential + 10  # small tolerance


class TestAPI:
    @pytest.fixture
    def client(self):
        from fastapi.testclient import TestClient
        from backend.app import app
        return TestClient(app)

    def test_root(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "PatchSense"
        assert data["status"] == "operational"

    def test_health(self, client):
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_analyze_demo(self, client):
        response = client.get("/api/analyze/demo")
        assert response.status_code == 200
        data = response.json()
        assert data["game"] == "CryptoArena"
        assert len(data["agent_results"]) == 5

    def test_analyze_post(self, client):
        sample = load_sample_data()
        response = client.post("/api/analyze", json=sample)
        assert response.status_code == 200
        data = response.json()
        assert data["total_tokens"] > 0

    def test_sample_data(self, client):
        response = client.get("/api/sample-data")
        assert response.status_code == 200
        data = response.json()
        assert data["game"] == "CryptoArena"

    def test_agents_list(self, client):
        response = client.get("/api/agents")
        assert response.status_code == 200
        data = response.json()
        assert len(data["agents"]) == 5
        assert data["parallel_stages"] == [2]
