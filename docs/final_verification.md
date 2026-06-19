# Final Verification Record

Last local verification performed on 2026-06-19.

## Implementation

- Local browser dashboard starts at `http://127.0.0.1:8765/`.
- CLI entry point works with `python -m cognitive_vault`.
- Vault encryption/decryption works.
- Wrong master password fails.
- Risk scoring identifies the suspicious demo URL.
- Decision matrix blocks critical risk when the user is fatigued.

## Tests

Command:

```powershell
$env:PYTHONPATH='src'
& 'C:\Users\osid-\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m unittest discover -s tests -v
```

Result:

```text
Ran 13 tests
OK
```

## Presentation

Command:

```powershell
& 'C:\Users\osid-\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' tools\build_presentation.mjs
```

Result:

```text
outputs/CognitiveVault_Defense.pptx
10 slides
```

## Not Verified Locally

- LaTeX PDF compilation, because no local LaTeX compiler is installed.
- Git commits or GitHub push, because Git is not installed.
- Turnitin receipt, because only the student can submit it.
- Demo video narration, because it must use the student's own voice.
