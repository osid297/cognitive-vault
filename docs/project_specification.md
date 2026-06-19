# Project Specification

## Selected Project

**CognitiveVault: a local cognitive cyber defense password manager prototype.**

The approved research idea is strong, but a full production password manager,
browser extension, ML pipeline, and human-subject study are too large for a
make-up/final project timeline. This project therefore implements a defendable
prototype of the core concept:

- encrypted local credential vault,
- explainable site risk classifier,
- local cognitive-load estimator,
- decision matrix that adds security friction,
- local browser dashboard for demonstration.

## Research Question

Can a local password manager prototype reduce risky autofill behavior by using
both website risk signals and a lightweight estimate of the user's cognitive
state?

## Scope

In scope:

- Local CLI application and browser dashboard.
- Local encrypted vault file.
- Argon2id key derivation.
- AES-256-GCM authenticated encryption.
- Site risk scoring from URL structure, similarity to protected domains, and
  optional TLS certificate checks.
- Local typing baseline and fatigue estimate.
- Explainable decision matrix.
- README, report skeleton, demo script, and defense notes.

Out of scope:

- Browser extension integration.
- Actual autofill into websites.
- Cloud synchronization.
- Mobile support.
- Production-grade phishing detection.
- Validated ML model or SHAP explanations.
- Real human-subject experiment.

## MVP Features

1. Create an encrypted vault.
2. Add, list, and view credentials.
3. Analyze a URL and show risk tier with explanations.
4. Calibrate and assess cognitive state locally.
5. Combine risk tier and cognitive state into an action.
6. View the workflow through a local web UI.
7. Run automated tests.

## Optional Bonus Features

- Export a sanitized demo transcript.
- Add optional SHAP support only if a real labeled dataset is used.
- Add browser-extension mockup screenshots.
- Add GitHub release with a zipped source package.

## Architecture

```text
Browser Dashboard / CLI
 |-- Vault module
 |    |-- Argon2id key derivation
 |    |-- AES-GCM encrypted JSON file
 |
 |-- Risk classifier
 |    |-- URL lexical features
 |    |-- protected-domain similarity
 |    |-- optional TLS certificate features
 |
 |-- Fatigue estimator
 |    |-- local typing samples
 |    |-- aggregate baseline only
 |
 |-- Decision matrix
      |-- allow / confirm / delay / block actions
```

## Folder Structure

```text
.
|-- README.md
|-- LICENSE
|-- pyproject.toml
|-- requirements.txt
|-- src/cognitive_vault/
|   |-- web_assets/
|-- tests/
|-- docs/
|-- report/
```

## Development Milestones

1. Scaffold repository and package metadata.
2. Implement crypto and vault storage.
3. Implement site risk scoring.
4. Implement cognitive-load estimator.
5. Implement decision matrix.
6. Add local web dashboard.
7. Add tests and fix failures.
8. Write README and usage instructions.
9. Prepare LaTeX report.
10. Record demo video.
11. Prepare presentation defense answers.

## GitHub Commit Plan

Use real commits. Do not fake old history or timestamps.

Suggested sequence:

1. `chore: scaffold cognitive vault project`
2. `feat: add encrypted local vault with argon2id and aes-gcm`
3. `feat: add explainable site risk classifier`
4. `feat: add local cognitive load estimator`
5. `feat: add decision matrix and CLI workflow`
6. `feat: add local web dashboard`
7. `test: cover vault risk fatigue decision and web helpers`
8. `docs: write readme project specification and demo guide`
9. `docs: add latex report draft and defense briefing`

## README Outline

- Project title and short explanation.
- Why the project matters.
- Features.
- What is not implemented.
- Installation.
- Browser UI and CLI demo commands.
- Testing.
- Architecture.
- Security notes.
- GitHub metadata suggestions.
- License.

## Report Outline

1. Abstract
2. Introduction
3. Related Work
4. Methodology
5. Implementation
6. Results and Demo
7. Limitations
8. Conclusion and Future Work
9. References

## Demo Video Outline

1. Introduce the problem.
2. Explain the four components.
3. Open the browser dashboard.
4. Create a vault.
5. Add a credential.
6. Analyze a normal site.
7. Analyze a suspicious look-alike site.
8. Run fatigue assessment.
9. Show decision matrix output.
10. State limitations honestly.
11. Conclude with future work.
