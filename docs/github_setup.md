# GitHub Setup Guide

Git is not currently available on this machine. Install Git or GitHub Desktop
before pushing.

## Recommended Repository

- Name: `cognitive-vault`
- URL: `https://github.com/osid297/cognitive-vault`
- Visibility: public or private according to course rules.
- Description:
  `Local cognitive cyber defense password manager prototype with encrypted vault, explainable site risk scoring, fatigue-aware decisions, and no cloud telemetry.`
- Topics:
  `password-manager`, `cybersecurity`, `argon2id`, `aes-gcm`, `phishing-defense`, `human-centric-security`, `usable-security`, `explainable-ai`, `python`, `research-project`

## Commit Plan

Use real commits. Do not fake old timestamps.

```text
chore: scaffold cognitive vault project
feat: add encrypted local vault with argon2id and aes-gcm
feat: add explainable site risk classifier
feat: add local cognitive load estimator
feat: add decision matrix and CLI workflow
feat: add local browser dashboard
test: cover vault risk fatigue decision and web api
docs: add report demo defense and presentation materials
```

## Commands After Installing Git

```powershell
cd "C:\Users\osid-\Documents\New project"
git init
git add .
git status
git commit -m "chore: scaffold cognitive vault project"
```

For the best history, create the commits gradually by staging related files.
If time is short, a single honest commit is better than fake history.

## Release

Created GitHub release:

- Tag: `v0.1.0-research-prototype`
- Title: `CognitiveVault v0.1.0 Research Prototype`
- URL: `https://github.com/osid297/cognitive-vault/releases/tag/v0.1.0-research-prototype`
