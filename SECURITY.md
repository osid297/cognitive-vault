# Security Policy

## Project Status

CognitiveVault is a research prototype for a university project. It is not
production password-manager software and has not received a professional
security audit.

## Sensitive Data

Do not commit real vault files, real passwords, or real fatigue baseline data.
The repository `.gitignore` excludes local vault files, demo data, and local
runtime logs.

## Reporting Issues

For course evaluation, report issues through the project repository issue
tracker after the repository is created. Include:

- operating system,
- Python version,
- command or UI action,
- expected behavior,
- actual behavior,
- whether the issue affects vault confidentiality or integrity.

## Known Security Limitations

- No browser extension integration.
- No operating-system keychain integration.
- No secure memory locking.
- No secure recovery flow.
- No synchronization or sharing protocol.
- No formal threat model validation.
- No third-party audit.
