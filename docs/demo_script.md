# Demo Video Script

Target length: 5 to 7 minutes.

Use your own voice. Do not read mechanically. The goal is to sound like a
student explaining a project he actually built.

## Opening

Hello, my name is [your name]. This project is called CognitiveVault. It is a
local password manager prototype, but the main idea is not only storing
passwords. The main idea is to make the password manager aware of risky login
contexts.

Normal password managers reduce the burden of remembering many passwords, but
they can still be blind to context. If I am tired and I open a website that
looks almost like a real service, autofill can become dangerous. So this project
combines encrypted vault storage, website risk analysis, a simple cognitive-load
estimate, and a decision matrix.

## Architecture Explanation

There are four components.

First, the vault uses Argon2id to derive a key from the master password and
AES-GCM to encrypt the vault file. The master password and encryption key are
not stored.

Second, the site risk classifier analyzes the URL. It checks whether HTTPS is
used, whether the domain has suspicious lexical patterns, whether it is similar
to a protected domain already stored in the vault, and optionally whether TLS
certificate information looks risky.

Third, the cognitive estimator uses a local typing sample. It compares typing
speed and typo rate with a local baseline. This is only a prototype, but it
shows how the system can add friction when the user appears fatigued.

Fourth, the decision matrix combines website risk and cognitive state. For
example, a high-risk site while fatigued leads to blocking autofill and adding a
cool-down period.

## Browser Demo

Start the browser dashboard:

```powershell
$env:PYTHONPATH='src'
& 'C:\Users\osid-\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m cognitive_vault.web
```

Open `http://127.0.0.1:8765/`.

On the Vault tab, create a vault using `demo.vault.json` and a demo master
password. Then add an `Example Bank` credential for `https://example.com`.

On the Site Risk tab, analyze:

```text
https://example.com
```

Then analyze:

```text
http://examp1e.com/login
```

Explain:

The UI shows the risk tier, numeric score, and feature-level reasons. The
suspicious domain uses HTTP and is one edit away from the protected domain.

On the Cognitive State tab, create one calibration sample and one assessment
sample. Then go to the Decision Matrix tab, select `Fatigued`, and run a
decision for the suspicious URL.

## CLI Backup

Create a vault:

```powershell
cognitive-vault init --vault demo.vault.json
```

Add a credential and run the decision:

```powershell
cognitive-vault add --vault demo.vault.json --service "Example Bank" --url https://example.com --username student@example.com --generate
cognitive-vault decide --vault demo.vault.json --url http://examp1e.com/login --state fatigued --no-network
```

Explain:

Here I simulate the user being fatigued. The decision matrix blocks autofill and
recommends a cool-down or later review. This is the cognitive cyber defense
idea: the system does not only warn; it changes the action.

Optional fatigue demo:

```powershell
cognitive-vault fatigue calibrate
cognitive-vault fatigue assess
```

## Limitations Section

Be honest:

This is not a production password manager. It is not a browser extension, so it
does not actually autofill websites. The risk classifier is not a validated ML
model; it is a transparent scoring model. The fatigue estimator uses a simple
typing sample and would require a longer study before real deployment. Also,
TLS and domain signals can be noisy, so this system should support user
judgment, not replace it.

## Closing

The contribution of this project is a working local prototype of a password
manager that connects cryptography, site risk, human state, and security
friction. The code is intentionally small enough to explain, and every decision
is visible in the terminal output.
