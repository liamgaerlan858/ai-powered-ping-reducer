#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
import sys

from optimizer_core import (
    OptimizationProfile,
    generate_action_plan,
    generate_powershell_script,
    save_profile_bundle,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AI Windows 11 Gaming/Work Optimizer prototype"
    )

    sub = parser.add_subparsers(dest="command", required=True)

    apply_cmd = sub.add_parser("apply", help="Create optimized profile artifacts")
    apply_cmd.add_argument("--mode", required=True, choices=["gaming", "balanced", "work"])
    apply_cmd.add_argument("--game", default="fortnite")
    apply_cmd.add_argument("--quality", type=int, default=35)
    apply_cmd.add_argument("--optimization-level", type=int, default=75)
    apply_cmd.add_argument(
        "--power-plan",
        default="ultimate_performance",
        choices=["power_saver", "balanced", "high_performance", "ultimate_performance"],
    )
    apply_cmd.add_argument(
        "--oc-preset",
        default="balanced",
        choices=["stability", "balanced", "aggressive", "full_fidelity"],
    )
    apply_cmd.add_argument("--fps-target", type=int, default=240)
    apply_cmd.add_argument("--resolution-scale", type=int, default=90)
    apply_cmd.add_argument("--disable-game-bar", action="store_true", default=True)
    apply_cmd.add_argument("--no-disable-game-bar", dest="disable_game_bar", action="store_false")
    apply_cmd.add_argument("--hags", action="store_true", default=True)
    apply_cmd.add_argument("--no-hags", dest="hags", action="store_false")
    apply_cmd.add_argument("--nvidia-reflex", action="store_true", default=True)
    apply_cmd.add_argument("--no-nvidia-reflex", dest="nvidia_reflex", action="store_false")
    apply_cmd.add_argument("--background-services-reduction", type=int, default=60)
    apply_cmd.add_argument("--output-dir", type=Path, default=Path("output"))
    apply_cmd.add_argument(
        "--generate-script",
        type=Path,
        help="Optional PowerShell script output path, e.g. output/apply_profile.ps1",
    )

    return parser


def cmd_apply(args: argparse.Namespace) -> int:
    profile = OptimizationProfile(
        mode=args.mode,
        game=args.game,
        quality=args.quality,
        optimization_level=args.optimization_level,
        power_plan=args.power_plan,
        oc_preset=args.oc_preset,
        fps_target=args.fps_target,
        resolution_scale=args.resolution_scale,
        disable_game_bar=args.disable_game_bar,
        hags=args.hags,
        nvidia_reflex=args.nvidia_reflex,
        background_services_reduction=args.background_services_reduction,
    )

    bundle = save_profile_bundle(profile, args.output_dir)
    plan = generate_action_plan(profile)

    print("=== Optimization Plan ===")
    for line in plan:
        print(f"- {line}")

    print("\n=== Files ===")
    for name, path in bundle.items():
        print(f"{name}: {path}")

    if args.generate_script:
        script = generate_powershell_script(profile)
        args.generate_script.parent.mkdir(parents=True, exist_ok=True)
        args.generate_script.write_text(script, encoding="utf-8")
        print(f"powershell_script: {args.generate_script}")

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "apply":
        return cmd_apply(args)

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
