from __future__ import annotations

import argparse
import getpass
import sys
import time
from pathlib import Path

from .decision import decide
from .fatigue import DEFAULT_BASELINE_PATH, DEFAULT_PHRASE, assess_sample, load_baseline, make_sample, save_baseline_sample
from .risk import RiskAnalysis, analyze_url
from .vault import Vault, VaultError, generate_password


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except KeyboardInterrupt:
        print("\nCancelled.", file=sys.stderr)
        return 130
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cognitive-vault",
        description="Local cognitive cyber defense password manager prototype.",
    )
    subcommands = parser.add_subparsers(required=True)

    init_parser = subcommands.add_parser("init", help="create a new encrypted vault")
    init_parser.add_argument("--vault", type=Path, default=Path("cognitive.vault.json"))
    init_parser.set_defaults(func=cmd_init)

    add_parser = subcommands.add_parser("add", help="add a credential to the vault")
    add_parser.add_argument("--vault", type=Path, default=Path("cognitive.vault.json"))
    add_parser.add_argument("--service", required=True)
    add_parser.add_argument("--url", required=True)
    add_parser.add_argument("--username", required=True)
    add_parser.add_argument("--password")
    add_parser.add_argument("--generate", action="store_true", help="generate a strong password")
    add_parser.add_argument("--notes", default="")
    add_parser.set_defaults(func=cmd_add)

    list_parser = subcommands.add_parser("list", help="list services stored in the vault")
    list_parser.add_argument("--vault", type=Path, default=Path("cognitive.vault.json"))
    list_parser.set_defaults(func=cmd_list)

    get_parser = subcommands.add_parser("get", help="show one stored credential")
    get_parser.add_argument("--vault", type=Path, default=Path("cognitive.vault.json"))
    get_parser.add_argument("--query", required=True)
    get_parser.add_argument("--show-password", action="store_true")
    get_parser.set_defaults(func=cmd_get)

    analyze_parser = subcommands.add_parser("analyze", help="analyze site risk")
    analyze_parser.add_argument("--url", required=True)
    analyze_parser.add_argument("--vault", type=Path)
    analyze_parser.add_argument("--known-domain", action="append", default=[])
    analyze_parser.add_argument("--no-network", action="store_true", help="skip TLS certificate checks")
    analyze_parser.set_defaults(func=cmd_analyze)

    decide_parser = subcommands.add_parser("decide", help="combine site risk and cognitive state")
    decide_parser.add_argument("--url", required=True)
    decide_parser.add_argument("--state", required=True, choices=["fresh", "routine", "fatigued", "Fresh", "Routine", "Fatigued"])
    decide_parser.add_argument("--vault", type=Path)
    decide_parser.add_argument("--known-domain", action="append", default=[])
    decide_parser.add_argument("--no-network", action="store_true")
    decide_parser.set_defaults(func=cmd_decide)

    fatigue_parser = subcommands.add_parser("fatigue", help="calibrate or assess cognitive state")
    fatigue_subcommands = fatigue_parser.add_subparsers(required=True)
    calibrate_parser = fatigue_subcommands.add_parser("calibrate", help="add a typing baseline sample")
    calibrate_parser.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE_PATH)
    calibrate_parser.add_argument("--phrase", default=DEFAULT_PHRASE)
    calibrate_parser.set_defaults(func=cmd_fatigue_calibrate)

    assess_parser = fatigue_subcommands.add_parser("assess", help="assess current cognitive state")
    assess_parser.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE_PATH)
    assess_parser.add_argument("--phrase", default=DEFAULT_PHRASE)
    assess_parser.set_defaults(func=cmd_fatigue_assess)

    return parser


def cmd_init(args: argparse.Namespace) -> int:
    first = getpass.getpass("Create master password: ")
    second = getpass.getpass("Confirm master password: ")
    if first != second:
        raise VaultError("Master passwords do not match")
    Vault.create(args.vault, first)
    print(f"Created encrypted vault: {args.vault}")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    vault = _open_vault(args.vault)
    password = args.password
    if args.generate:
        password = generate_password()
    if not password:
        password = getpass.getpass("Credential password: ")
    entry = vault.add(
        service=args.service,
        url=args.url,
        username=args.username,
        password=password,
        notes=args.notes,
    )
    print(f"Added credential: {entry.service} ({entry.url})")
    if args.generate:
        print(f"Generated password: {password}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    vault = _open_vault(args.vault)
    entries = vault.list_entries()
    if not entries:
        print("Vault is empty.")
        return 0
    for entry in entries:
        print(f"- {entry.service} | {entry.username} | {entry.url}")
    return 0


def cmd_get(args: argparse.Namespace) -> int:
    vault = _open_vault(args.vault)
    entry = vault.find(args.query)
    print(f"Service : {entry.service}")
    print(f"URL     : {entry.url}")
    print(f"Username: {entry.username}")
    if args.show_password:
        print(f"Password: {entry.password}")
    else:
        print("Password: ******** (use --show-password to reveal)")
    if entry.notes:
        print(f"Notes   : {entry.notes}")
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    analysis = _analyze_from_args(args)
    _print_analysis(analysis)
    return 0


def cmd_decide(args: argparse.Namespace) -> int:
    analysis = _analyze_from_args(args)
    _print_analysis(analysis)
    outcome = decide(analysis.tier, args.state)
    print("\nDecision")
    print(f"  Action     : {outcome.action}")
    print(f"  Severity   : {outcome.severity}")
    print(f"  Explanation: {outcome.explanation}")
    return 0


def cmd_fatigue_calibrate(args: argparse.Namespace) -> int:
    sample = _capture_typing_sample(args.phrase)
    save_baseline_sample(sample, args.baseline)
    print("Saved baseline sample.")
    print(f"  Speed    : {sample.characters_per_second:.2f} chars/sec")
    print(f"  Typo rate: {sample.typo_rate:.2%}")
    print(f"  Baseline : {args.baseline}")
    return 0


def cmd_fatigue_assess(args: argparse.Namespace) -> int:
    sample = _capture_typing_sample(args.phrase)
    assessment = assess_sample(sample, load_baseline(args.baseline))
    print(f"State: {assessment.state}")
    print(f"Score: {assessment.score}/100")
    print(f"Speed: {sample.characters_per_second:.2f} chars/sec")
    print(f"Typo rate: {sample.typo_rate:.2%}")
    print("Reasons:")
    for reason in assessment.reasons:
        print(f"  - {reason}")
    return 0


def _open_vault(path: Path) -> Vault:
    password = getpass.getpass("Master password: ")
    return Vault.open(path, password)


def _known_domains(args: argparse.Namespace) -> list[str]:
    domains = list(args.known_domain or [])
    if getattr(args, "vault", None):
        vault = _open_vault(args.vault)
        domains.extend(vault.protected_domains())
    return domains


def _analyze_from_args(args: argparse.Namespace) -> RiskAnalysis:
    return analyze_url(args.url, protected_domains=_known_domains(args), include_network=not args.no_network)


def _print_analysis(analysis: RiskAnalysis) -> None:
    print(f"URL : {analysis.url}")
    print(f"Host: {analysis.host}")
    print(f"Risk: {analysis.tier} ({analysis.score}/100)")
    print("Explanation:")
    if not analysis.features:
        print("  - No notable risk features were detected.")
    for feature in sorted(analysis.features, key=lambda item: item.contribution, reverse=True):
        sign = "+" if feature.contribution >= 0 else ""
        print(f"  - {feature.name}: {feature.value} ({sign}{feature.contribution})")
        print(f"    {feature.explanation}")


def _capture_typing_sample(phrase: str):
    print("Type the phrase exactly, then press Enter.")
    print(f"Phrase: {phrase}")
    input("Press Enter when ready...")
    start = time.perf_counter()
    typed = input("> ")
    elapsed = time.perf_counter() - start
    return make_sample(phrase, typed, elapsed)
