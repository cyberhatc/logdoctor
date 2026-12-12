# LogDoctor: why is my Linux broken?

**Pitch:** Run one command. Get the cause, the proof, and a safe fix, all on your own machine.

*Name check: a web server log analyzer called [LogDoctor](https://github.com/elB4RTO/LogDoctor) already exists, including an AUR package named `logdoctor`. Pick a variant before publishing.*

## 1. Research: what already exists
Using a local LLM on logs is **not new**. Examples:
- [journal-guardian](https://github.com/delirehberi/journal-guardian): watches journalctl and asks Ollama for fixes.
- [ai-log-analyzer](https://github.com/mguertler/ai-log-analyzer): turns logs into admin reports with an LLM.
- [logatory](https://github.com/T0nd3/logatory): log scanning with optional LLM explanations and a dashboard.
- [journald-summary](https://github.com/juusolatva/journald-summary): deduplicated failure reports across hosts.

So "AI reads your logs" will not stand out. LogDoctor should be **a doctor for desktop users that shows its evidence and works even without AI**.

## 2. What makes it different
| Feature | What the user gets |
|---|---|
| Symptom first | `logdoctor wifi`, `logdoctor sound`, `logdoctor boot`, `logdoctor gpu`, `logdoctor disk` |
| Evidence | Every diagnosis quotes the exact log lines and command output behind it |
| Rules before AI | Known faults are matched by rules; the model only explains unknown ones |
| Safe fixes | Shows the command, its risk and how to undo it; never runs without a yes |
| Verify | Re-checks after a fix and says whether it worked |
| Share | `logdoctor report` makes a redacted summary for forums and issues |
| Community rules | One fault = one YAML file plus one sample log |

The community rules are the growth engine: a beginner can contribute without reading the core code.

## 3. Architecture
`collectors → redactor → rule engine → (local LLM if no match) → safety checker → terminal UI`

- **Collectors:** `journalctl -o json`, `dmesg`, `systemctl --failed`, `lsblk`, `lspci -k`, `rfkill`, `nmcli`, package manager logs.
- **Redactor:** removes usernames, hostnames, IP and MAC addresses, tokens.
- **Rule engine:** pattern plus confirming checks, with a confidence level.
- **LLM adapter:** Ollama or llama.cpp; output must follow a fixed JSON format.
- **Safety checker:** commands come from an allowlist; anything from the model is shown as a suggestion only.

**Stack:** Python 3.11+, Typer (commands), Rich (output), PyYAML, pytest. Ship with pipx first, then AUR and .deb.

## 4. Example rule
```yaml
id: wifi-rfkill-soft-block
symptom: wifi
check: rfkill list wifi
match: "Soft blocked: yes"
cause: Wi-Fi is switched off in software.
fix:
  command: rfkill unblock wifi
  risk: low
  undo: rfkill block wifi
verify: "Soft blocked: no"
```

## 5. Security
- Log text is **untrusted input**. Anyone who can write to a log could plant instructions for the model.
- The model never executes anything and never builds a command that runs automatically.
- Run as a normal user; ask for sudo only for a specific step.
- No telemetry and no network calls except to the local model.

## 6. Roadmap
| Stage | Time | Done when |
|---|---|---|
| 1. Collect and redact | Week 1 | Runs on Ubuntu; no personal data in output |
| 2. Rule engine, 15 rules | Weeks 2–3 | Each rule passes on a sample log |
| 3. Local model | Week 4 | Unknown errors explained with cited lines |
| 4. Fix, undo, verify | Week 5 | Tested in virtual machines |
| 5. Launch | Week 6 | 30 rules, demo GIF, docs, Fedora and Arch support started |

## 7. Quality bar
- Build a "broken Linux lab": VM scripts that deliberately cause each fault.
- Publish a scorecard: faults detected, wrong diagnoses, time taken, with and without the model.
- "I don't know" is an acceptable answer. A confident wrong fix is not.

## 8. Repo and launch
```
logdoctor/  core/  collectors/  rules/  lab/  tests/  docs/
```
MIT or Apache-2.0 license, CONTRIBUTING.md, a rule template and "good first issue" labels. Open the README with a 15-second GIF. Share on r/linux, Hacker News and college Linux groups.

**Main risks:** differences between distros (start with one), bad advice (rules, confirmation, undo), slow laptops (the tool must be useful with no model).
