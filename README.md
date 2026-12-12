# LogDoctor

**Run one command. Get the cause, the proof, and a safe fix — all on your own machine.**

```
logdoctor wifi
logdoctor sound
logdoctor boot
logdoctor gpu
logdoctor disk
logdoctor report
```

## What makes it different

| Feature | What you get |
|---|---|
| Symptom first | `logdoctor wifi`, `logdoctor sound`, ... |
| Evidence | Every diagnosis quotes the exact log lines behind it |
| Rules before AI | Known faults matched by rules; the model only explains unknown ones |
| Safe fixes | Shows the command, its risk and how to undo it; never runs without a yes |
| Verify | Re-checks after a fix and says whether it worked |
| Share | `logdoctor report` makes a redacted summary for forums and issues |
| Community rules | One fault = one YAML file plus one sample log |

## Install

```bash
pipx install logdoctor
```

Or from source:

```bash
git clone https://github.com/cyberhatc/logdoctor.git
cd logdoctor
pip install -e .
logdoctor wifi
```

### Name check

A web server log analyzer called [LogDoctor](https://github.com/elB4RTO/LogDoctor)
already exists (AUR package `logdoctor`). Our PyPI package name `logdoctor` is
available, but for AUR we publish as `logdoctor-linux` to avoid the conflict.

## Architecture

`collectors → redactor → rule engine → (local LLM if no match) → safety checker → terminal UI`

## Contributing

Community rules are the growth engine: add one YAML file plus a sample log — no core code required. See `CONTRIBUTING.md` (coming).

## License

MIT
