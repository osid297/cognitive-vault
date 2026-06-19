# Final Submission Guide

## What To Submit

- GitHub repository URL: `https://github.com/osid297/cognitive-vault`
- Report PDF exported from the LaTeX source.
- Demo video with your voice narration.
- Turnitin receipt/report.
- Presentation deck or exported PDF.

## Files To Know

- App entry point: `src/cognitive_vault/web.py`
- CLI entry point: `src/cognitive_vault/cli.py`
- Main README: `README.md`
- LaTeX report: `report/main.tex`
- References: `report/references.bib`
- Demo script: `docs/demo_script.md`
- Defense briefing: `docs/defense_briefing.md`
- Presentation: `outputs/CognitiveVault_Defense.pptx`
- GitHub release: `https://github.com/osid297/cognitive-vault/releases/tag/v0.1.0-research-prototype`

## Final Local Checks

```powershell
$env:PYTHONPATH='src'
& 'C:\Users\osid-\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m unittest discover -s tests -v
& 'C:\Users\osid-\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' tools\build_presentation.mjs
```

Then start the UI:

```powershell
$env:PYTHONPATH='src'
& 'C:\Users\osid-\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m cognitive_vault.web
```

Open `http://127.0.0.1:8765/`.

## Demo Recording Flow

1. Start the UI.
2. Click **New Demo Path**.
3. Enter a demo master password.
4. Create the vault.
5. Add the Example Bank credential.
6. Analyze `http://examp1e.com/login`.
7. Run the decision matrix with `Fatigued`.
8. State limitations clearly.

## Non-Negotiable Honesty Points

- Do not say it prevents phishing.
- Do not say it uses SHAP.
- Do not say it is production-ready.
- Do not claim a real user study.
- Do not invent Turnitin or GitHub evidence.
