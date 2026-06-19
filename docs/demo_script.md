# Demo Video Script

Target length: 5 to 7 minutes.

## Opening

Hello, my name is [your name]. This is CognitiveVault, my research project prototype for Dr. Enis Karaarslan's course. The idea is a local password manager that does not treat every autofill request equally. Before releasing a credential, it checks the website risk, estimates the user's current cognitive state, and applies a decision matrix.

## Motivation

Password managers reduce password reuse and memory burden, but autofill can still be dangerous on spoofed websites. My project explores a human-centered defense layer: if the site looks suspicious, or if the user appears fatigued, the manager adds friction or blocks autofill.

## Architecture

The project has five parts. First, the crypto layer stores the vault locally using Argon2id and AES-GCM. Second, the site-risk model extracts local URL and certificate features. Third, the cognitive estimator uses aggregate typing, reaction, correction, and mouse-jitter metrics. Fourth, the decision matrix combines these signals. Fifth, the dashboard and browser extension demonstrate the full flow.

## Demo Step 1: Start The App

Show the terminal:

```powershell
python -m cognitive_vault.cli serve --port 8765
```

Open:

```text
http://127.0.0.1:8765/
```

Say: The backend is local. The vault and fatigue profile are stored under the local `data` folder and are ignored by Git.

## Demo Step 2: Create The Vault

Create a vault with a demo master password. Explain that the password is used to derive an encryption key, and the key is not stored. Add the default demo credential for the local demo login page.

## Demo Step 3: Site Risk

Analyze:

```text
https://github.com/login
```

Then analyze:

```text
https://githab.com/login
```

Say: The second URL is similar to a protected domain, so the transparent model raises the risk. I can show the contribution bars instead of just saying "AI says risky."

## Demo Step 4: Cognitive State

Type in the behavior probe, press reaction test, then assess. Say: This is not reading the content of the password. It only computes aggregate metrics like typing speed, correction rate, reaction latency, and mouse jitter.

## Demo Step 5: Decision Matrix

Run the decision for:

```text
http://127.0.0.1:8765/demo/login
```

Then try a suspicious URL. Explain how Low/Routine can allow autofill, but High/Fatigued blocks or delays it.

## Demo Step 6: Extension

Open browser extension settings, enable developer mode, and load the `extension` folder. Open:

```text
http://127.0.0.1:8765/demo/login
```

Click the extension. It asks the local API for a decision. If allowed, click Request Autofill and show that the fields are filled.

If the popup says "Confirm And Autofill", explain that this click is the friction step. The backend still refused automatic release, but the user can intentionally confirm a low-risk case.

## Limitations

Be direct:

- The classifier is a transparent prototype, not a production phishing detector.
- The fatigue estimator is not clinically or experimentally validated.
- The extension has broad permissions for demonstration.
- Real password managers require many features this project does not include, such as secure recovery, audited memory handling, mobile support, synchronization, and real MFA integration.

## Closing

The main contribution is the architecture: a password manager can consider both website context and user state before releasing secrets. I built a working local prototype, documented the limitations, and kept all sensitive data local.
