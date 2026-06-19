"""Command-line entry point for CognitiveVault."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .fatigue import assess_fatigue, default_profile, sample_from_dict
from .risk import assess_url
from .server import run_server


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CognitiveVault research prototype")
    subparsers = parser.add_subparsers(dest="command")

    server_parser = subparsers.add_parser("serve", help="start the local dashboard/API")
    server_parser.add_argument("--host", default="127.0.0.1")
    server_parser.add_argument("--port", type=int, default=8765)
    server_parser.add_argument("--data-dir", type=Path, default=Path.cwd() / "data")

    risk_parser = subparsers.add_parser("risk", help="analyze one URL")
    risk_parser.add_argument("url")
    risk_parser.add_argument("--protected-domain", action="append", default=[])
    risk_parser.add_argument("--live-tls", action="store_true")

    fatigue_parser = subparsers.add_parser("fatigue", help="classify one aggregate behavior sample")
    fatigue_parser.add_argument("--typing-cps", type=float, default=4.2)
    fatigue_parser.add_argument("--typo-rate", type=float, default=0.04)
    fatigue_parser.add_argument("--correction-rate", type=float, default=0.05)
    fatigue_parser.add_argument("--reaction-ms", type=float, default=450)
    fatigue_parser.add_argument("--mouse-jitter", type=float, default=8)

    args = parser.parse_args(argv)
    if args.command in (None, "serve"):
        run_server(args.host if args.command else "127.0.0.1", args.port if args.command else 8765, args.data_dir if args.command else None)
        return 0
    if args.command == "risk":
        risk = assess_url(args.url, args.protected_domain, live_tls=args.live_tls)
        print(json.dumps(asdict(risk), indent=2))
        return 0
    if args.command == "fatigue":
        sample = sample_from_dict(
            {
                "typing_cps": args.typing_cps,
                "typo_rate": args.typo_rate,
                "correction_rate": args.correction_rate,
                "reaction_ms": args.reaction_ms,
                "mouse_jitter": args.mouse_jitter,
            }
        )
        print(json.dumps(asdict(assess_fatigue(sample, default_profile())), indent=2))
        return 0
    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
