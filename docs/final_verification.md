# Final Verification

Verification date: 2026-06-20

## Commands Run

```powershell
python -m pytest -q
```

Result:

```text
7 passed
```

```powershell
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

Result:

```text
report/main.pdf compiled with resolved references.
```

```powershell
node tools/build_presentation.mjs
```

Result:

```text
outputs/presentation/CognitiveVault_Defense.pptx generated.
```

## Manual Checks

- Local server started on `http://127.0.0.1:8765/`.
- Dashboard loaded in the in-app browser.
- Vault was created and unlocked with a demo password.
- Demo credential was added.
- `https://githab.com/login` was analyzed as a higher-risk lookalike.
- The local API returned healthy status.

## Remaining Student Tasks

- Replace the report author line with your real name/student information if required.
- Record the demo video with your own voice.
- Upload the final PDF to Turnitin and keep the receipt.
- Review the defense briefing before the presentation.
