"""PatchSense CLI - Command line interface for patch analysis."""
import click
import asyncio
import json
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.services.pipeline import run_pipeline, load_sample_data


@click.group()
@click.version_option(version="1.0.0", prog_name="patchsense")
def cli():
    """PatchSense - AI patch notes analyzer for GameFi meta shifts."""
    pass


@cli.command()
@click.option("--input", "-i", "input_file", type=click.Path(exists=True), help="Path to patch data JSON file")
@click.option("--output", "-o", "output_file", type=click.Path(), help="Output file for results")
@click.option("--format", "-f", "fmt", type=click.Choice(["json", "text"]), default="text", help="Output format")
def analyze(input_file, output_file, fmt):
    """Analyze patch notes through the multi-agent pipeline."""
    if input_file:
        with open(input_file) as f:
            data = json.load(f)
    else:
        data = load_sample_data()
        click.echo("Using sample data (no input file specified)\n")

    click.echo("🎮 PatchSense Multi-Agent Analysis")
    click.echo("=" * 50)

    result = asyncio.run(run_pipeline(data))

    if fmt == "json":
        output = result.model_dump_json(indent=2)
    else:
        output = format_text_report(result)

    if output_file:
        with open(output_file, "w") as f:
            f.write(output)
        click.echo(f"\n✅ Results saved to {output_file}")
    else:
        click.echo(output)


@cli.command()
@click.option("--format", "-f", "fmt", type=click.Choice(["json", "text"]), default="text", help="Output format")
def report(fmt):
    """Generate a full patch report from sample data."""
    click.echo("📊 Generating PatchSense Report...")
    click.echo("")

    result = asyncio.run(run_pipeline())

    if fmt == "json":
        click.echo(result.model_dump_json(indent=2))
    else:
        click.echo(format_text_report(result))


@cli.command()
def demo():
    """Run a demo analysis with sample data and show agent pipeline."""
    click.echo("🎮 PatchSense Demo - Multi-Agent GameFi Analysis")
    click.echo("=" * 55)
    click.echo("")

    result = asyncio.run(run_pipeline())

    # Show agent pipeline
    click.echo("🤖 Agent Pipeline Execution:")
    click.echo("-" * 40)
    for agent in result.agent_results:
        model_badge = f"[{agent.model_used.value}]"
        tokens = f"{agent.tokens_used} tokens" if agent.tokens_used > 0 else "no tokens"
        click.echo(f"  ✅ {agent.agent_name} {model_badge} - {tokens} ({agent.duration_ms:.1f}ms)")

    click.echo("")
    click.echo(f"⚡ Total: {result.total_tokens} tokens in {result.total_duration_ms:.1f}ms")
    click.echo("")

    # Show report summary
    click.echo("📋 Report Summary:")
    click.echo("-" * 40)
    click.echo(f"  {result.report.summary}")
    click.echo("")

    # Show winners
    click.echo("🏆 Winners:")
    for w in result.report.winners:
        click.echo(f"  • {w.entity} ({w.entity_type}) - {w.win_probability:.0%} confidence")

    click.echo("")
    click.echo("💡 Recommendations:")
    for rec in result.report.recommendations:
        click.echo(f"  • {rec}")

    click.echo("")
    click.echo("✅ Demo complete! Run 'patchsense analyze --format json' for full output.")


def format_text_report(result) -> str:
    """Format pipeline result as readable text."""
    lines = []
    lines.append(f"\n📊 PatchSense Analysis Report - {result.game} v{result.patch_version}")
    lines.append("=" * 60)
    lines.append("")
    lines.append("📋 Summary:")
    lines.append(f"  {result.report.summary}")
    lines.append("")
    lines.append("🔑 Key Insights:")
    for insight in result.report.key_insights:
        lines.append(f"  • {insight}")
    lines.append("")
    lines.append("📈 Meta Predictions:")
    for pred in result.report.meta_predictions:
        lines.append(f"  • {pred.hero}: Tier {pred.predicted_tier} ({pred.confidence:.0%} confidence)")
    lines.append("")
    lines.append("💰 Impact Scores:")
    for score in result.report.impact_scores:
        arrow = "↑" if score.direction == "buff" else "↓" if score.direction == "nerf" else "→"
        lines.append(f"  • {score.item} {arrow} {score.impact_score}/10 - {score.market_effect}")
    lines.append("")
    lines.append("🏆 Winners:")
    for w in result.report.winners:
        lines.append(f"  • {w.entity} ({w.entity_type}) - {w.win_probability:.0%}")
        lines.append(f"    {w.reasoning}")
    lines.append("")
    lines.append("💡 Recommendations:")
    for rec in result.report.recommendations:
        lines.append(f"  • {rec}")
    lines.append("")
    lines.append(f"⚡ Token Usage: {result.total_tokens} total ({result.total_duration_ms:.1f}ms)")
    for agent, tokens in result.report.token_usage.items():
        if agent != "total":
            lines.append(f"    {agent}: {tokens}")
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    cli()
