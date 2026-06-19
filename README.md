# CognitiveVault

Repository: https://github.com/osid297/cognitive-vault

CognitiveVault is a local research prototype for a password manager that adds
context-aware defenses around ordinary vault storage. It combines four parts:

1. an encrypted local vault,
2. a site risk classifier,
3. a small cognitive-load estimator, and
4. a decision matrix that decides whether autofill should be allowed, delayed,
   confirmed, or blocked.

The project is intentionally modest. It is not a production password manager,
not a browser extension, and not a validated phishing detector. It is a working
prototype built to explore the idea that a password manager should consider
both website risk and user state before helping with a login.

## Why This Project Exists

Traditional password managers reduce the burden of remembering many passwords,
but they often treat all login contexts similarly. A familiar bank domain and a
new typo-squatting domain can both trigger the same kind of autofill behavior.
CognitiveVault asks a research question:

> Can a local password manager prototype add useful security friction when the
> site looks suspicious or the user appears cognitively overloaded?

## Features

- Local vault encryption with Argon2id key derivation and AES-256-GCM.
- Master password is never stored; the encryption key is derived per session.
- Credentials are stored only inside an encrypted JSON vault file.
- Local site risk analysis using URL, lexical, domain-similarity, and optional
  TLS certificate features.
- Explainable risk output using per-feature contributions.
- Local cognitive-load calibration and assessment using typing speed and typo
  rate. Only aggregate metrics are stored.
- Decision matrix combining site risk and cognitive state.
- CLI interface that is easy to demo and inspect.
- Local browser dashboard for a visual demo.
- Unit tests for crypto, risk scoring, fatigue scoring, and decision logic.

## What Is Not Implemented

- No browser extension autofill integration.
- No cloud synchronization.
- No telemetry or remote analytics.
- No validated machine-learning model.
- No SHAP library integration. The current prototype uses transparent additive
  feature contributions. SHAP is listed as future work because it requires a
  real labeled dataset and a trained local model.

## Installation

Use Python 3.11 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e .
```

If you are using the bundled Codex Python on this machine, replace `python`
with:

```powershell
& 'C:\Users\osid-\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
```

## Quick Demo

### Browser UI

Start the local dashboard:

```powershell
$env:PYTHONPATH='src'
& 'C:\Users\osid-\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m cognitive_vault.web
```

Open:

```text
http://127.0.0.1:8765/
```

The dashboard has tabs for the encrypted vault, site risk analysis, cognitive
state, and the decision matrix.

### CLI

Create a vault:

```powershell
cognitive-vault init --vault demo.vault.json
```

Add a credential:

```powershell
cognitive-vault add --vault demo.vault.json --service "Example Bank" --url https://example.com --username student@example.com
```

List saved services:

```powershell
cognitive-vault list --vault demo.vault.json
```

Analyze a suspicious URL against the saved vault domains:

```powershell
cognitive-vault analyze --vault demo.vault.json --url http://examp1e.com/login
```

Run a fatigue calibration sample:

```powershell
cognitive-vault fatigue calibrate
```

Assess current state:

```powershell
cognitive-vault fatigue assess
```

Combine risk and cognitive state:

```powershell
cognitive-vault decide --vault demo.vault.json --url http://examp1e.com/login --state fatigued
```

## Testing

```powershell
python -m unittest discover -s tests
```

Current local verification covers vault crypto, wrong-password failure, vault
persistence, risk scoring, fatigue scoring, decision mapping, web JSON helpers,
and the HTTP API flow.

## Presentation

An editable PowerPoint defense deck is generated at:

```text
outputs/CognitiveVault_Defense.pptx
```

Rebuild it with:

```powershell
& 'C:\Users\osid-\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' tools\build_presentation.mjs
```

The release package is available at:

```text
https://github.com/osid297/cognitive-vault/releases/tag/v0.1.0-research-prototype
```

## Architecture

```text
src/cognitive_vault/
  cli.py          command-line interface
  web.py          local HTTP server and JSON API
  crypto.py       Argon2id + AES-GCM encryption helpers
  vault.py        encrypted vault service
  risk.py         site risk feature extraction and scoring
  fatigue.py      local baseline and cognitive-state estimator
  decision.py     risk/state decision matrix
  util.py         shared helpers
  web_assets/     browser dashboard files
tools/
  build_presentation.mjs  repeatable PowerPoint deck generator
```

## Security Notes

This project is a research prototype. It uses modern primitives, but production
password managers require far more engineering: hardened memory handling,
browser integration audits, secure update channels, recovery flows, side-channel
analysis, platform keychain integration, and professional security review.

## GitHub Repository Settings

Suggested GitHub description:

> Local cognitive cyber defense password manager prototype with encrypted vault,
> explainable site risk scoring, fatigue-aware decisions, and no cloud telemetry.

Suggested topics:

`password-manager`, `cybersecurity`, `argon2id`, `aes-gcm`, `phishing-defense`,
`human-centric-security`, `usable-security`, `explainable-ai`, `python`,
`research-project`

## License

MIT License. See [LICENSE](LICENSE).
