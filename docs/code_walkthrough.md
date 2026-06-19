# Code Walkthrough

This file is for presentation preparation. You should be able to explain these
files without memorizing every line.

## `src/cognitive_vault/crypto.py`

- `KdfParameters`: stores Argon2id settings and salt.
- `new_kdf_parameters()`: creates a fresh random salt.
- `derive_key()`: derives a 32-byte key from the master password.
- `encrypt_payload()`: serializes the vault payload and encrypts it with
  AES-GCM.
- `decrypt_payload()`: verifies and decrypts the vault envelope. A wrong master
  password raises `VaultCryptoError`.

Main defense point: the master password and derived key are not written to disk.

## `src/cognitive_vault/vault.py`

- `Credential`: dataclass for one stored credential.
- `Vault.create()`: creates a new encrypted vault file.
- `Vault.open()`: decrypts an existing vault.
- `Vault.save()`: re-encrypts the payload after changes.
- `Vault.add()`: validates and stores a new credential.
- `Vault.list_entries()`: returns entries sorted by service name.
- `Vault.find()`: finds one credential by service, ID, or URL.
- `Vault.protected_domains()`: extracts saved domains for look-alike detection.
- `generate_password()`: creates a random password with mixed character types.

Main defense point: the vault is real and encrypted, but it is not production
software.

## `src/cognitive_vault/risk.py`

- `analyze_url()`: main risk-classifier function.
- `_lexical_features()`: checks URL/domain features such as Punycode, digits,
  hyphens, length, and subdomain depth.
- `_domain_similarity_feature()`: compares the analyzed domain with saved vault
  domains using sequence similarity and edit distance.
- `_tls_features()`: optionally checks TLS certificate validity, age, and expiry.
- `_tier()`: maps the numeric score to Low, Medium, High, or Critical.

Main defense point: this is an explainable scoring classifier, not a validated
ML model.

## `src/cognitive_vault/fatigue.py`

- `TypingSample`: one typing measurement.
- `save_baseline_sample()`: stores aggregate speed and typo metrics locally.
- `assess_sample()`: compares a new sample with the baseline.
- `make_sample()`: creates a sample from a phrase, typed text, and elapsed time.

Main defense point: the estimator stores aggregate metrics and should be treated
as weak context, not medical or psychological diagnosis.

## `src/cognitive_vault/decision.py`

- `Decision`: action, severity, and explanation.
- `decide()`: deterministic matrix combining risk tier and cognitive state.

Main defense point: the matrix adds friction when risk or fatigue rises.

## `src/cognitive_vault/cli.py`

- `build_parser()`: defines all CLI commands.
- `cmd_init()`: creates a vault.
- `cmd_add()`: adds a credential.
- `cmd_list()`: lists stored services.
- `cmd_get()`: displays one credential.
- `cmd_analyze()`: prints URL risk analysis.
- `cmd_decide()`: prints risk analysis and decision matrix result.
- `cmd_fatigue_calibrate()`: records a baseline sample.
- `cmd_fatigue_assess()`: estimates Fresh, Routine, or Fatigued.

Main defense point: the CLI keeps the prototype transparent and easy to demo.

## `src/cognitive_vault/web.py`

- `CognitiveVaultHandler`: local HTTP handler for the dashboard and JSON API.
- `/api/vault/init`: creates a vault.
- `/api/vault/add`: adds one credential.
- `/api/vault/list`: lists stored entries without exposing passwords.
- `/api/risk/analyze`: returns site risk analysis as JSON.
- `/api/fatigue/calibrate`: stores one aggregate baseline sample.
- `/api/fatigue/assess`: returns Fresh, Routine, or Fatigued.
- `/api/decision`: combines risk and state into one action.

Main defense point: the UI is a thin local layer over the same tested modules,
not a separate implementation.

## `src/cognitive_vault/web_assets/`

- `index.html`: dashboard structure and tabs.
- `app.css`: responsive visual design.
- `app.js`: browser-side API calls and result rendering.

Main defense point: the dashboard is local-only and does not use remote
telemetry or third-party APIs.
