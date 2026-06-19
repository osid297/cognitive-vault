# Presentation Outline

Use the generated deck at `outputs/CognitiveVault_Defense.pptx`.

## Slide Flow

1. **CognitiveVault**
   - Say this is a local cognitive cyber defense password-manager prototype.
   - Emphasize the four parts: vault, risk, cognitive state, decision matrix.

2. **Problem**
   - Password managers reduce password burden, but autofill can still be risky.
   - The project adds context-aware friction.

3. **Architecture**
   - Explain that the browser UI and CLI both call the same modules.
   - Everything is local-only.

4. **Cryptographic Foundation**
   - Argon2id derives the key.
   - AES-GCM encrypts and authenticates the vault payload.
   - Master password is not stored.

5. **Site Risk Classifier**
   - Show how `http://examp1e.com/login` becomes Critical.
   - Explain feature contributions instead of claiming magical AI.

6. **Cognitive State + Decision**
   - The estimator uses typing speed and typo rate against a local baseline.
   - The decision matrix maps risk plus state to action.

7. **Demo Flow**
   - Open the dashboard.
   - Create vault, add credential, analyze suspicious URL, run decision.

8. **Limitations**
   - No browser extension.
   - No validated ML model.
   - No real user study.
   - No production security audit.

9. **What I Can Defend**
   - Real encrypted vault.
   - Explainable risk scoring.
   - Local-only data flow.
   - Honest limitations and tests.

10. **Sources**
    - Mention that full BibTeX is in `report/references.bib`.

## Build Command

```powershell
& 'C:\Users\osid-\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' tools\build_presentation.mjs
```
