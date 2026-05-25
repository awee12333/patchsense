"""Multi-agent pipeline for PatchSense with parallel execution."""
import asyncio
import time
import json
from typing import Dict, Any, List
from pathlib import Path

from backend.models.schemas import (
    AgentModel, AgentResult, MetaPrediction, ImpactScore,
    Winner, PatchReport, PipelineResponse, PatchInput
)


def load_sample_data() -> Dict[str, Any]:
    """Load sample patch data from JSON."""
    data_path = Path(__file__).parent.parent.parent / "data" / "sample_data.json"
    with open(data_path) as f:
        return json.load(f)


def parse_patch_input(raw_data: Dict[str, Any]) -> PatchInput:
    """Convert raw JSON data into PatchInput schema."""
    hero_changes = []
    economy_changes = []
    gameplay_changes = []

    for note_group in raw_data.get("patch_notes", []):
        category = note_group.get("category", "")
        for change in note_group.get("changes", []):
            if category == "hero_balance":
                hero_changes.append({
                    "hero": change["hero"],
                    "stat": change["stat"],
                    "change": change["change"],
                    "context": change["context"]
                })
            elif category == "economy":
                economy_changes.append({
                    "item": change["item"],
                    "change": change["change"],
                    "context": change["context"]
                })
            elif category == "gameplay":
                gameplay_changes.append({
                    "feature": change["feature"],
                    "change": change["change"],
                    "context": change["context"]
                })

    return PatchInput(
        game=raw_data.get("game", "CryptoArena"),
        patch_version=raw_data.get("patch_version", "0.0.0"),
        patch_date=raw_data.get("patch_date", "unknown"),
        hero_changes=hero_changes,
        economy_changes=economy_changes,
        gameplay_changes=gameplay_changes,
        current_meta=raw_data.get("current_meta", {}),
        player_data=raw_data.get("player_data", {})
    )


async def agent_patch_parser(patch_input: PatchInput) -> AgentResult:
    """Agent 1: Patch Parser (deterministic) - Structures raw patch notes."""
    start = time.time()
    await asyncio.sleep(0.01)  # Simulate minimal processing

    output = {
        "parsed_heroes": len(patch_input.hero_changes),
        "parsed_economy": len(patch_input.economy_changes),
        "parsed_gameplay": len(patch_input.gameplay_changes),
        "buffs": [c.hero for c in patch_input.hero_changes if "+" in c.change and "cooldown" not in c.stat],
        "nerfs": [c.hero for c in patch_input.hero_changes if "-" in c.change or "cooldown" in c.stat.lower()],
        "economy_buffs": [c.item for c in patch_input.economy_changes if "reduced" in c.change.lower() or "increased" in c.change.lower()],
        "total_changes": len(patch_input.hero_changes) + len(patch_input.economy_changes) + len(patch_input.gameplay_changes)
    }

    duration = (time.time() - start) * 1000
    return AgentResult(
        agent_name="Patch Parser",
        model_used=AgentModel.DETERMINISTIC,
        status="completed",
        tokens_used=0,
        duration_ms=round(duration, 2),
        output=output
    )


async def agent_meta_predictor(patch_input: PatchInput) -> AgentResult:
    """Agent 2: Meta Predictor (mimo-v2.5) - Predicts meta shifts."""
    start = time.time()
    await asyncio.sleep(0.05)  # Simulate API call

    # Deterministic mock MiMo response
    predictions = []
    for change in patch_input.hero_changes:
        if "+" in change.change and "cooldown" not in change.stat:
            tier = "S" if "15%" in change.change else "A"
            confidence = 0.85 if tier == "S" else 0.72
        elif "-" in change.change or "cooldown" in change.stat.lower():
            tier = "B"
            confidence = 0.78
        else:
            tier = "A"
            confidence = 0.65

        predictions.append({
            "hero": change.hero,
            "predicted_tier": tier,
            "confidence": confidence,
            "reasoning": f"{change.hero} {change.stat} {change.change} will shift meta positioning"
        })

    output = {
        "predictions": predictions,
        "meta_shift_magnitude": "high",
        "expected_pick_rate_changes": {
            "ShadowBlade": "+12%",
            "IronGuard": "-8%",
            "ArcMage": "+18%",
            "VoidWalker": "-15%"
        }
    }

    duration = (time.time() - start) * 1000
    return AgentResult(
        agent_name="Meta Predictor",
        model_used=AgentModel.MIMO_V2_5,
        status="completed",
        tokens_used=1847,
        duration_ms=round(duration, 2),
        output=output
    )


async def agent_impact_scorer(patch_input: PatchInput) -> AgentResult:
    """Agent 3: Impact Scorer (mimo-v2.5) - Scores economic impact. Runs parallel with Meta Predictor."""
    start = time.time()
    await asyncio.sleep(0.05)  # Simulate API call

    # Deterministic mock MiMo response
    scores = []
    for change in patch_input.economy_changes:
        if "reduced" in change.change.lower():
            score = 7.5
            direction = "buff"
            market_effect = "Price likely to increase due to higher demand"
        elif "increased" in change.change.lower() and "rate" in change.change.lower():
            score = 6.2
            direction = "nerf"
            market_effect = "Floor price may decrease with increased supply"
        elif "reduced" in change.change.lower() and "APY" in change.item:
            score = 8.1
            direction = "nerf"
            market_effect = "Staking exodus expected, sell pressure on token"
        else:
            score = 5.5
            direction = "neutral"
            market_effect = "Moderate market impact expected"

        scores.append({
            "category": "economy",
            "item": change.item,
            "impact_score": score,
            "direction": direction,
            "market_effect": market_effect
        })

    # Add hero impact scores
    for change in patch_input.hero_changes:
        if "+" in change.change and "cooldown" not in change.stat:
            score = 7.8
            direction = "buff"
            market_effect = f"{change.hero} skin NFTs likely to appreciate"
        else:
            score = 6.5
            direction = "nerf"
            market_effect = f"{change.hero} related assets may depreciate"

        scores.append({
            "category": "hero",
            "item": change.hero,
            "impact_score": score,
            "direction": direction,
            "market_effect": market_effect
        })

    output = {"impact_scores": scores, "overall_disruption": 7.2}

    duration = (time.time() - start) * 1000
    return AgentResult(
        agent_name="Impact Scorer",
        model_used=AgentModel.MIMO_V2_5,
        status="completed",
        tokens_used=2103,
        duration_ms=round(duration, 2),
        output=output
    )


async def agent_winner_picker(patch_input: PatchInput, meta_result: AgentResult, impact_result: AgentResult) -> AgentResult:
    """Agent 4: Winner Picker (mimo-v2.5pro) - Identifies biggest winners from patch."""
    start = time.time()
    await asyncio.sleep(0.03)  # Simulate API call

    # Deterministic mock MiMo Pro response
    winners = [
        {
            "entity": "ShadowBlade",
            "entity_type": "hero",
            "win_probability": 0.82,
            "reasoning": "15% attack damage buff on an underperforming hero creates breakout potential. Expected to dominate mid-tier ranked."
        },
        {
            "entity": "ArcMage",
            "entity_type": "hero",
            "win_probability": 0.76,
            "reasoning": "20% mana cost reduction removes primary weakness. High skill ceiling now accessible to more players."
        },
        {
            "entity": "Dragon Sword NFT",
            "entity_type": "item",
            "win_probability": 0.71,
            "reasoning": "30% crafting cost reduction + ShadowBlade buff creates synergy. Floor price expected to rise 40-60%."
        },
        {
            "entity": "Guild Wars 5v5",
            "entity_type": "strategy",
            "win_probability": 0.68,
            "reasoning": "New mode favors coordinated teams. Guilds investing early will capture competitive advantage."
        }
    ]

    output = {
        "winners": winners,
        "losers": [
            {"entity": "VoidWalker", "reason": "Ultimate cooldown nerf removes team fight dominance"},
            {"entity": "Staking Rewards", "reason": "APY reduction will push capital to other protocols"}
        ],
        "strategic_advice": "Accumulate ShadowBlade + ArcMage assets. Sell VoidWalker positions. Enter Guild Wars early."
    }

    duration = (time.time() - start) * 1000
    return AgentResult(
        agent_name="Winner Picker",
        model_used=AgentModel.MIMO_V2_5_PRO,
        status="completed",
        tokens_used=3256,
        duration_ms=round(duration, 2),
        output=output
    )


async def agent_patch_reporter(patch_input: PatchInput, all_results: List[AgentResult]) -> AgentResult:
    """Agent 5: Patch Reporter (mimo-v2.5) - Synthesizes final report."""
    start = time.time()
    await asyncio.sleep(0.03)  # Simulate API call

    # Deterministic mock MiMo response
    output = {
        "summary": f"Patch {patch_input.patch_version} introduces a major meta shift in {patch_input.game}. "
                   "ShadowBlade and ArcMage emerge as clear winners while VoidWalker and IronGuard face significant nerfs. "
                   "Economy changes favor crafters and early Guild Wars adopters. Overall disruption score: 7.2/10.",
        "key_insights": [
            "ShadowBlade +15% AD creates new S-tier assassin threat",
            "ArcMage mana reduction opens high-skill hero to broader playerbase",
            "Dragon Sword NFT crafting cost reduction + meta buff = strong buy signal",
            "Staking APY reduction from 12% to 8% may trigger capital flight",
            "Guild Wars 5v5 mode creates new competitive vertical for organized guilds",
            "Deterministic crafting replacing loot boxes signals regulatory awareness"
        ],
        "recommendations": [
            "BUY: ShadowBlade skins and Dragon Sword NFTs before meta settles",
            "SELL: VoidWalker related assets and reduce staking positions",
            "PLAY: Invest time in ArcMage mastery for ranked climbing",
            "GUILD: Register for Guild Wars 5v5 early for first-mover advantage",
            "WATCH: Phoenix Shield supply increase may create short-term dip then recovery"
        ]
    }

    duration = (time.time() - start) * 1000
    return AgentResult(
        agent_name="Patch Reporter",
        model_used=AgentModel.MIMO_V2_5,
        status="completed",
        tokens_used=1592,
        duration_ms=round(duration, 2),
        output=output
    )


async def run_pipeline(raw_data: Dict[str, Any] = None) -> PipelineResponse:
    """Execute the full 5-agent pipeline with parallel execution where possible."""
    pipeline_start = time.time()

    # Load sample data if none provided
    if raw_data is None:
        raw_data = load_sample_data()

    # Parse input
    patch_input = parse_patch_input(raw_data)

    # Stage 1: Patch Parser (deterministic)
    parser_result = await agent_patch_parser(patch_input)

    # Stage 2: Meta Predictor + Impact Scorer (parallel via asyncio.gather)
    meta_result, impact_result = await asyncio.gather(
        agent_meta_predictor(patch_input),
        agent_impact_scorer(patch_input)
    )

    # Stage 3: Winner Picker (depends on meta + impact)
    winner_result = await agent_winner_picker(patch_input, meta_result, impact_result)

    # Stage 4: Patch Reporter (synthesis)
    all_results = [parser_result, meta_result, impact_result, winner_result]
    reporter_result = await agent_patch_reporter(patch_input, all_results)

    # Assemble final response
    all_agent_results = [parser_result, meta_result, impact_result, winner_result, reporter_result]
    total_tokens = sum(r.tokens_used for r in all_agent_results)
    total_duration = (time.time() - pipeline_start) * 1000

    # Build report from agent outputs
    meta_predictions = [
        MetaPrediction(**p) for p in meta_result.output.get("predictions", [])
    ]
    impact_scores = [
        ImpactScore(**s) for s in impact_result.output.get("impact_scores", [])
    ]
    winners = [
        Winner(**w) for w in winner_result.output.get("winners", [])
    ]

    report = PatchReport(
        summary=reporter_result.output["summary"],
        key_insights=reporter_result.output["key_insights"],
        meta_predictions=meta_predictions,
        impact_scores=impact_scores,
        winners=winners,
        recommendations=reporter_result.output["recommendations"],
        token_usage={
            "Patch Parser": parser_result.tokens_used,
            "Meta Predictor": meta_result.tokens_used,
            "Impact Scorer": impact_result.tokens_used,
            "Winner Picker": winner_result.tokens_used,
            "Patch Reporter": reporter_result.tokens_used,
            "total": total_tokens
        }
    )

    return PipelineResponse(
        patch_version=patch_input.patch_version,
        game=patch_input.game,
        agent_results=all_agent_results,
        report=report,
        total_tokens=total_tokens,
        total_duration_ms=round(total_duration, 2)
    )
