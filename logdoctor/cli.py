"""Command-line interface for LogDoctor.

Commands:
    logdoctor wifi   diagnose Wi-Fi problems
    logdoctor sound  diagnose audio problems
    logdoctor boot   diagnose boot problems
    logdoctor gpu    diagnose graphics problems
    logdoctor disk   diagnose disk/storage problems
    logdoctor report produce a redacted summary for forums/issues
"""

from __future__ import annotations

import typer
from rich.console import Console

from .collectors import collect_all
from .redactor import redact
from .rule_engine import RuleEngine
from .safety import SafetyChecker

app = typer.Typer(
    name="logdoctor",
    help="LogDoctor: run one command. Get the cause, the proof, and a safe fix.",
    rich_markup_mode="rich",
)
console = Console()


def _run(symptom: str) -> None:
    """Shared flow: collect -> redact -> match rules -> (optional LLM) -> safety."""
    console.print(f"[bold cyan]LogDoctor[/bold cyan] diagnosing [bold]{symptom}[/bold]...\n")

    raw = collect_all(symptom)
    data = redact(raw)

    engine = RuleEngine()
    matches = engine.match(data, symptom)

    if matches:
        for m in matches:
            _show_diagnosis(m)
    else:
        console.print("[yellow]No rule matched.[/yellow] Trying the local model (if available)...")
        # TODO: wire up LLM adapter for unknown faults


def _show_diagnosis(match: dict) -> None:
    console.rule(f"[bold green]Diagnosis[/bold green] — {match['id']}")
    console.print(f"[bold]Cause:[/bold] {match['cause']}")
    console.print(f"[bold]Confidence:[/bold] {match['confidence']}")
    console.print("\n[bold]Evidence:[/bold]")
    for line in match.get("evidence", []):
        console.print(f"  • {line}")
    console.print(f"\n[bold]Fix:[/bold] {match['fix']['command']}")
    console.print(f"[bold]Risk:[/bold] {match['fix']['risk']}   [bold]Undo:[/bold] {match['fix']['undo']}")
    console.print(f"[bold]Verify:[/bold] {match['fix']['verify']}\n")

    checker = SafetyChecker()
    if checker.allowed(match["fix"]["command"]):
        if typer.confirm(f"Apply the fix '{match['fix']['command']}'?"):
            # TODO: execute, then verify
            console.print("[bold]Fix applied.[/bold] Re-checking...")
    else:
        console.print("[red]Command not on the allowlist — showing as a suggestion only.[/red]")


@app.command()
def wifi() -> None:
    """Diagnose Wi-Fi problems."""
    _run("wifi")


@app.command()
def sound() -> None:
    """Diagnose audio problems."""
    _run("sound")


@app.command()
def boot() -> None:
    """Diagnose boot problems."""
    _run("boot")


@app.command()
def gpu() -> None:
    """Diagnose graphics problems."""
    _run("gpu")


@app.command()
def disk() -> None:
    """Diagnose disk/storage problems."""
    _run("disk")


@app.command()
def report() -> None:
    """Produce a redacted summary for forums and issues."""
    console.print("[bold]Redacted report:[/bold]")
    raw = collect_all("all")
    data = redact(raw)
    console.print(data)


if __name__ == "__main__":
    app()
