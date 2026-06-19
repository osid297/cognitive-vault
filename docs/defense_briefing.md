# Defense Briefing

## One-Minute Explanation

CognitiveVault is a local password-manager prototype with an adaptive autofill gate. It stores demo credentials in an encrypted vault. Before autofill, it analyzes the target website, estimates whether the user appears fresh, routine, or fatigued, and uses a decision matrix to allow, confirm, delay, or block credential release.

## What Makes It Different

Most password-manager demos focus only on vault encryption. This project keeps that foundation but adds context. The risky moment is not only "can an attacker decrypt the vault?" It is also "will the software release the right credential to the wrong page while the user is inattentive?"

## Likely Questions And Answers

### Why Argon2id?

Argon2id is designed to be memory-hard, which makes large-scale guessing more expensive than simple fast hashes. I used the implementation from `cryptography`, with a random salt per vault encryption.

### Why AES-GCM?

AES-GCM gives authenticated encryption. That means the vault content is encrypted and tampering is detected during decryption.

### Is your risk model machine learning?

It is a transparent linear model with calibrated weights. I describe it as ML-style or model-based, not as a validated trained classifier. I chose this because I can explain every feature and contribution in a strict evaluation.

### Why did you not implement SHAP?

SHAP is valuable for explaining complex models, but this prototype uses a transparent model where the contribution is exactly `feature_value * weight`. Adding SHAP without a real trained model would be unnecessary and possibly misleading.

### How is fatigue measured?

The UI computes aggregate signals: typing characters per second, typo markers, backspace/correction rate, reaction latency, and mouse jitter. The backend compares those values against a local baseline.

### Is this privacy-safe?

It is privacy-conscious but not magically privacy-perfect. It does not upload behavior data or store raw keystrokes. It stores aggregate baseline metrics locally. The report lists this data as sensitive.

### What happens if the model is wrong?

The decision matrix is conservative. Suspicious cases add friction or block autofill; low-risk cases can proceed. In production, false positives and false negatives would require user studies and careful tuning.

### Can this replace Bitwarden or KeePass?

No. It is a research prototype to demonstrate a security idea. Real managers need audited cryptography, recovery design, synchronization, secure memory handling, platform integration, and long-term maintenance.

### What is the main technical achievement?

The full loop works: vault creation, encrypted persistence, URL risk analysis, cognitive-state estimation, decision-making, dashboard visualization, API endpoints, and browser-extension autofill gating.

### What would you improve first?

I would replace the calibrated risk model with a trained and evaluated phishing classifier, add a proper browser-extension permission model, and run a small user study to measure whether adaptive friction reduces risky autofill.

## Code Defense Checklist

- Be able to open `crypto.py` and explain Argon2id plus AES-GCM.
- Be able to open `risk.py` and show the feature weights and contribution calculation.
- Be able to open `fatigue.py` and explain that only aggregate metrics are stored.
- Be able to open `decision.py` and explain the matrix.
- Be able to show the extension calling the local API before filling fields.
