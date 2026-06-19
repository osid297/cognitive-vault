# Defense Briefing

## One-Minute Explanation

CognitiveVault is a local password manager research prototype with both a CLI
and a browser dashboard. It encrypts a vault using Argon2id and AES-GCM,
analyzes login URLs for risk, estimates user fatigue from local typing behavior,
and uses a decision matrix to decide whether autofill should be allowed,
confirmed, delayed, or blocked.

## What You Must Be Able to Explain

- Argon2id is used to derive a key from the master password.
- AES-GCM provides confidentiality and integrity for the vault payload.
- The master password is never stored.
- The vault file is local-only.
- Site risk is based on visible/local features, not a remote reputation API.
- Explanations are feature contributions, not SHAP values.
- The fatigue estimator stores aggregate metrics, not raw behavioral logs.
- The decision matrix is deterministic and easy to audit.

## Likely Questions and Honest Answers

### Why not PBKDF2?

PBKDF2 is still used, but Argon2id is more suitable for password hashing because
it is memory-hard. That makes large-scale GPU/ASIC guessing more expensive.

### Is this a real password manager?

It is a working local vault prototype, but not production software. It can
create, encrypt, decrypt, and manage credentials, but it does not integrate with
a browser or operating-system keychain.

### Where is the machine learning model?

In this MVP I did not claim a validated ML model. I implemented a transparent
risk-scoring classifier because I did not have a reliable labeled phishing
dataset within the deadline. A future version could train a local model and use
SHAP for explanations.

### Why is avoiding fake ML important?

Because a classifier trained on synthetic labels would look impressive but would
not prove real detection ability. For a research project, it is better to be
honest about the prototype boundary.

### What data leaves the device?

No vault data or fatigue data is sent anywhere. The optional TLS certificate
check connects to the target host because that is how certificate inspection
works, but there is no third-party telemetry API.

### What fatigue data is stored?

Only aggregate metrics such as typing speed and typo rate. The current code does
not store raw typed text in the baseline file.

### Can the fatigue estimator be wrong?

Yes. It is a weak signal. It may misclassify stress, keyboard changes, injury,
or language differences as fatigue. That is why it should add friction, not lock
users out permanently.

### Why a CLI instead of a browser extension?

A CLI makes the prototype finishable and transparent. The research contribution
is the decision logic. Browser autofill integration would add a lot of platform
complexity and security review requirements.

### What happens if the master password is forgotten?

The vault cannot be decrypted. This is normal for zero-knowledge local
encryption, but it is a usability limitation.

### What are the most important limitations?

No browser integration, no validated phishing dataset, no real user study, no
memory-hard parameter tuning for all devices, no security audit, and no secure
recovery mechanism.

### Did AI write the project?

You can say: I used AI assistance as a coding and writing mentor, but I reviewed
the code, ran tests, and I can explain each component. I did not use fake
citations, fake results, or fake commit history.

## Strict Evaluator Traps

- Do not say it "prevents phishing." Say it "adds risk-aware friction."
- Do not say it "uses SHAP" unless you actually add SHAP.
- Do not say it is "zero knowledge" in a commercial-cloud sense. Say the local
  vault does not store the master password or derived key.
- Do not claim fatigue detection is scientifically validated.
- Do not claim TLS certificate age alone proves maliciousness.

## Short Code Map

- `crypto.py`: derives encryption keys and encrypts/decrypts vault payloads.
- `vault.py`: validates and stores credential entries.
- `risk.py`: extracts site risk features and calculates risk tier.
- `fatigue.py`: stores local baseline samples and estimates cognitive state.
- `decision.py`: maps risk plus state to action.
- `cli.py`: user-facing commands.
- `web.py`: local dashboard server and JSON API.
- `web_assets/`: HTML, CSS, and JavaScript for the dashboard.
