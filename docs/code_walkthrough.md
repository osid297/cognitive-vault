# Code Walkthrough

This document is written for presentation defense. It explains what each important file does and what you should be able to say about it.

## `src/cognitive_vault/crypto.py`

- `KdfConfig` stores Argon2id parameters.
- `derive_key()` converts the master password into a 256-bit key. The key is never written to disk.
- `encrypt_document()` serializes the vault payload and encrypts it with AES-GCM.
- `decrypt_document()` reverses the process and raises `VaultCryptoError` if the password is wrong or the file is corrupted.

Important defense point: AES-GCM provides confidentiality and integrity. If the ciphertext is modified, decryption fails.

## `src/cognitive_vault/vault.py`

- `Vault.create()` creates an empty encrypted vault.
- `Vault.open()` decrypts an existing vault.
- `add_entry()` validates input, normalizes the URL, adds the entry, and saves the encrypted file.
- `find_candidates()` matches the current hostname to stored credential hostnames.
- `autofill_payload()` returns the first matching credential only after the decision layer approves it.

Important defense point: the vault object is only available in memory after unlock.

## `src/cognitive_vault/risk.py`

- Extracts local features such as HTTPS usage, IP hostnames, punycode, digits, hyphen density, suspicious TLDs, login keywords, protected-domain similarity, and optional TLS certificate signals.
- Uses a transparent linear scoring model.
- Produces feature contributions so the user can see why the score changed.

Important defense point: this is not presented as a trained production phishing detector. It is a calibrated explainable model for a research prototype.

## `src/cognitive_vault/fatigue.py`

- Stores only aggregate baseline values, not raw text or mouse paths.
- `update_baseline()` updates a running mean.
- `assess_fatigue()` compares a current sample with the baseline and returns `Fresh`, `Routine`, or `Fatigued`.

Important defense point: the privacy-sensitive part is kept local and summarized.

## `src/cognitive_vault/decision.py`

- `decide_autofill()` combines risk tier, fatigue state, and credential matching.
- It returns an action, whether autofill is allowed, whether confirmation/review is needed, and rationale text.

Important defense point: the matrix is simple enough to inspect and explain.

## `src/cognitive_vault/server.py`

- Serves the dashboard and local API.
- Keeps state for the unlocked vault and the current fatigue profile.
- Implements extension endpoints:
  - `/api/extension/decision`
  - `/api/extension/autofill`

Important defense point: the browser extension does not directly read the vault file. It asks the local decision API.

## `src/cognitive_vault/web_assets/`

- `index.html` defines the dashboard sections.
- `styles.css` provides the visual layout.
- `app.js` calls the API and computes browser-side behavior samples.

Important defense point: the UI is not just decoration. It demonstrates and explains the system behavior.

## `extension/`

- `manifest.json` defines the browser extension.
- `popup.js` asks the local backend for decisions and autofill.
- `content.js` detects login fields and fills them only after approval.

Important defense point: broad extension permissions are a prototype limitation and are documented.

## `tests/`

- `test_crypto_vault.py` checks encryption/decryption and vault persistence.
- `test_risk_fatigue_decision.py` checks URL risk calibration and the high-risk/fatigued block case.
- `test_server_api.py` starts the API server on a random port and tests the create/add/decision flow.
