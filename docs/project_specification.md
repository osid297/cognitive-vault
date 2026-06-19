# Project Specification

## Title

CognitiveVault: A Local Cognitive Cyber Defense Password Manager Prototype

## Problem

Traditional password managers reduce password reuse and memory burden, but their autofill behavior can still be too automatic. If a spoofed website resembles a real service, or if the user is tired and inattentive, a password manager may release a credential at exactly the wrong moment.

## Goal

Build a working prototype that adds a local decision layer between the vault and the autofill action. The project is not trying to replace a commercial password manager. It demonstrates how site risk, user state, and vault matching can be combined into an explainable security decision.

## MVP Scope

- Local encrypted vault file.
- Argon2id master-key derivation.
- AES-256-GCM vault encryption.
- Dashboard to create/unlock vaults and add demo credentials.
- Local risk model for URL analysis.
- Cognitive-state estimator based on aggregate browser-side behavior metrics.
- Decision matrix that can allow, confirm, delay, or block autofill.
- Manifest V3 browser extension prototype.
- Tests, README, LaTeX report, and demo script.

## Optional Features Implemented

- Local demo login page for testing extension autofill.
- Live TLS signal collection toggle for URL analysis.
- Explainable contribution bars in the dashboard.
- CLI commands for URL risk and fatigue classification.

## Deliberately Not Implemented

- Real password generation.
- Cloud synchronization.
- Mobile support.
- Real MFA integration.
- SHAP explanations.
- Validated machine-learning training pipeline.

## Architecture

The implementation has five components:

1. `crypto.py`: derives a session key from the master password with Argon2id and encrypts/decrypts JSON vault documents with AES-GCM.
2. `vault.py`: stores entries in memory after unlock and writes the encrypted vault file after changes.
3. `risk.py`: extracts local URL/TLS/domain features and scores them with a transparent linear model.
4. `fatigue.py`: stores an aggregate personal baseline and classifies the current behavior sample.
5. `decision.py`: maps site risk plus cognitive state to an autofill policy.

The dashboard and extension both use `server.py`, which exposes a local HTTP API on `127.0.0.1`.

## Development Milestones

1. Create project skeleton and package metadata.
2. Implement crypto and vault storage.
3. Implement site-risk model and explanations.
4. Implement fatigue estimator and decision matrix.
5. Build dashboard UI and local API endpoints.
6. Build extension prototype.
7. Add tests and fix calibration issues.
8. Write README, report, demo script, and defense notes.
9. Compile artifacts and push to GitHub.

## Honest Research Claim

This is a prototype showing a feasible architecture. It does not claim measured security improvement, production readiness, or validated fatigue detection. Those would require controlled user studies, larger datasets, and professional security review.
