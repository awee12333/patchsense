"""Pydantic schemas for PatchSense pipeline."""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class AgentModel(str, Enum):
    DETERMINISTIC = "deterministic"
    MIMO_V2_5 = "mimo-v2.5"
    MIMO_V2_5_PRO = "mimo-v2.5pro"


class HeroChange(BaseModel):
    hero: str
    stat: str
    change: str
    context: str


class EconomyChange(BaseModel):
    item: str
    change: str
    context: str


class GameplayChange(BaseModel):
    feature: str
    change: str
    context: str


class PatchInput(BaseModel):
    game: str = "CryptoArena"
    patch_version: str = "3.2.1"
    patch_date: str = "2026-05-20"
    hero_changes: List[HeroChange] = []
    economy_changes: List[EconomyChange] = []
    gameplay_changes: List[GameplayChange] = []
    current_meta: Dict[str, Any] = {}
    player_data: Dict[str, Any] = {}


class AgentResult(BaseModel):
    model_config = {"protected_namespaces": ()}

    agent_name: str
    model_used: AgentModel
    status: str = "completed"
    tokens_used: int = 0
    duration_ms: float = 0.0
    output: Dict[str, Any] = {}


class MetaPrediction(BaseModel):
    hero: str
    predicted_tier: str
    confidence: float
    reasoning: str


class ImpactScore(BaseModel):
    category: str
    item: str
    impact_score: float = Field(ge=0.0, le=10.0)
    direction: str  # "buff", "nerf", "neutral"
    market_effect: str


class Winner(BaseModel):
    entity: str
    entity_type: str  # "hero", "item", "strategy"
    win_probability: float
    reasoning: str


class PatchReport(BaseModel):
    summary: str
    key_insights: List[str]
    meta_predictions: List[MetaPrediction]
    impact_scores: List[ImpactScore]
    winners: List[Winner]
    recommendations: List[str]
    token_usage: Dict[str, int]


class PipelineResponse(BaseModel):
    patch_version: str
    game: str
    agent_results: List[AgentResult]
    report: PatchReport
    total_tokens: int
    total_duration_ms: float
