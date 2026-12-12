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

import subprocess
from typing import Any

import typer
from rich.console import Console
from rich.panel import Panel

from .collectors import collect_all
from .llm_adapter import explain_unknown
from .redactor import redact
from .rule_engine import Match, RuleEngine
from .safety import SafetyChecker
from .verify import verify

app = typer.Typer(
    name="logdoctor",
    help="LogDoctor: run one command. Get the cause, the proof, and a safe fix.",
    rich_markup_mode="rich",
)
console = Console()


def _run_command(command: str) -> tuple[bool, str]:
    """Run a shell command safely; return (success, output)."""
    try:
        result = subprocess.run(
            command.split(), capture_output=True, text=True, timeout=60
        )
        return result.returncode == 0, (result.stdout + result.stderr).strip()
    except subprocess.TimeoutExpired:
        return False, "(command timed out)"
    except FileNotFoundError:
        return False, f"(command not found: {command.split()[0]})"
    except Exception as exc:  # noqa: BLE001
        return False, f"(error: {exc})"


def _show_diagnosis(match: Match) -> None:
    rule = match.rule
    console.rule(f"[bold green]Diagnosis[/bold green] — {rule.id}")
    console.print(f"[bold]Cause:[/bold] {rule.cause}")
    console.print(f"[bold]Confidence:[/bold] {match.confidence}")
    console.print("\n[bold]Evidence:[/bold]")
    for line in match.evidence or []:
        console.print(f"  • {line}")
    fix = rule.fix
    console.print(f"\n[bold]Fix:[/bold] {fix['command']}")
    console.print(f"[bold]Risk:[/bold] {fix['risk']}   [bold]Undo:[/bold] {fix['undo']}")
    console.print(f"[bold]Verify:[/bold] {fix['verify']}\n")


def _apply_diagnosis(match: Match) -> None:
    """Show a diagnosis, ask to apply the fix, then verify it worked."""
    _show_diagnosis(match)
    rule = match.rule
    fix = rule.fix
    command = fix.get("command")
    checker = SafetyChecker()

    if not command:
        console.print("[yellow]No fix command available for this diagnosis.[/yellow]\n")
        return

    if not checker.allowed(command):
        console.print(
            Panel(
                f"[red]SAFETY:[/red] '{command}' is not on the allowlist.\n"
                f"Run it yourself if you trust it: {command}\n"
                f"Undo: {fix.get('undo', 'N/A')}",
                title="Suggestion only",
                border_style="red",
            )
        )
        return

    if not typer.confirm(f"Apply the fix '{command}'?"):
        console.print("[yellow]Skipped.[/yellow]\n")
        return

    console.print(f"[cyan]Running:[/cyan] {command}")
    ok, output = _run_command(command)
    if ok:
        console.print("[green]Fix command ran successfully.[/green]")
    else:
        console.print(f"[red]Fix command failed:[/red] {output}")

    # Verify
    verify_cmd = fix.get("verify")
    if verify_cmd:
        console.print(f"[cyan]Verifying:[/cyan] {verify_cmd}")
        worked = verify(rule.fix)
        if worked:
            console.print("[bold green]VERIFIED:[/bold green] the fix worked.\n")
        else:
            console.print(
                "[bold yellow]NOT VERIFIED:[/bold yellow] the check did not pass. "
                "The issue may need a different fix.\n"
            )
    else:
        console.print("[yellow]No verify step defined.[/yellow]\n")


def _run(symptom: str) -> None:
    """Shared flow: collect -> redact -> match rules -> (optional LLM) -> safety -> fix -> verify."""
    console.print(f"[bold cyan]LogDoctor[/bold cyan] diagnosing [bold]{symptom}[/bold]...\n")

    raw = collect_all(symptom)
    data = redact(raw)

    engine = RuleEngine()
    matches = engine.match(data, symptom)

    if matches:
        for m in matches:
            _apply_diagnosis(m)
        return

    console.print("[yellow]No rule matched.[/yellow] Trying the local model (if available)...")
    # Build a single text blob from the collected logs for the model.
    log_text = "\n".join(
        f"[{k}]\n{v}" for k, v in data.__dataclass_fields__.items()  # type: ignore[attr-defined]
        if isinstance(getattr(data, k), str) and getattr(data, k).strip()
    )
    result = explain_unknown(log_text, symptom)
    if result:
        console.print("[green]Local model returned a diagnosis.[/green]\n")
        _apply_diagnosis_from_llm(result)
    else:
        console.print(
            "[red]No local model reachable and no rule matched.[/red]\n"
            "Tip: start Ollama (`ollama serve`) or add a rule in `logdoctor/rules/`.\n"
            "Run `logdoctor report` to create a redacted summary for forums."
        )


def _apply_diagnosis_from_llm(result: dict[str, Any]) -> None:
    """Render an LLM diagnosis and offer to apply its fix (suggestion only)."""
    console.rule("[bold blue]Model diagnosis[/bold blue]")
    console.print(f"[bold]Cause:[/bold] {result.get('cause', 'unknown')}")
    console.print(f"[bold]Confidence:[/bold] {result.get('confidence', 'low')}")
    console.print("\n[bold]Evidence:[/bold]")
    for line in result.get("evidence", []) or []:
        console.print(f"  • {line}")
    fix = result.get("fix", {})
    command = fix.get("command")
    console.print(f"\n[bold]Fix:[/bold] {command}")
    console.print(f"[bold]Risk:[/bold] {fix.get('risk', '?')}   [bold]Undo:[/bold] {fix.get('undo', 'N/A')}")
    console.print(f"[bold]Verify:[/bold] {fix.get('verify', 'N/A')}\n")

    checker = SafetyChecker()
    if command and checker.allowed(command) and typer.confirm(f"Apply '{command}'?"):
        ok, output = _run_command(command)
        console.print(
            "[green]Ran successfully.[/green]" if ok else f"[red]Failed:[/red] {output}"
        )
        if fix.get("verify") and verify(fix):
            console.print("[bold green]VERIFIED:[/bold green] the fix worked.\n")
        else:
            console.print("[yellow]Verification step did not pass.[/yellow]\n")
    else:
        console.print(
            Panel(
                f"[red]Suggestion only.[/red] {command or '(no command)'}\n"
                f"Undo: {fix.get('undo', 'N/A')}",
                title="LLM suggestion",
                border_style="blue",
            )
        )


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
