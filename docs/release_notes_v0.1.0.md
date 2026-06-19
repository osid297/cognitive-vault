# Release Notes: v0.1.0 Research Prototype

## Summary

This release is the first complete CognitiveVault research prototype. It is
submission-oriented: it includes a working implementation, local browser UI,
tests, documentation, LaTeX report draft, demo script, defense briefing, and an
editable PowerPoint deck.

## Included

- Local encrypted vault with Argon2id key derivation and AES-256-GCM.
- CLI workflow for vault creation, credential insertion/listing, URL analysis,
  fatigue calibration/assessment, and decision-matrix output.
- Browser dashboard at `http://127.0.0.1:8765/`.
- Explainable site risk scoring with feature contributions.
- Local cognitive-state estimator using typing speed and typo rate.
- Decision matrix for allow/confirm/delay/block actions.
- Unit and HTTP API tests.
- LaTeX report draft and BibTeX references.
- Editable presentation deck: `outputs/CognitiveVault_Defense.pptx`.

## Known Limitations

- Not a production password manager.
- No browser extension or real autofill integration.
- No cloud synchronization.
- No validated ML model or SHAP integration.
- No real user study.
- No professional security audit.

## Suggested Tag

`v0.1.0-research-prototype`
