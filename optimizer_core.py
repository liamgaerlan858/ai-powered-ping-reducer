from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
from typing import Dict, List


VALID_MODES = {"gaming", "balanced", "work"}
VALID_POWER_PLANS = {
    "power_saver",
    "balanced",
    "high_performance",
    "ultimate_performance",
}
VALID_OC_PRESETS = {"stability", "balanced", "aggressive", "full_fidelity"}


@dataclass
class OptimizationProfile:
    mode: str
    game: str
    quality: int
    optimization_level: int
    power_plan: str
    oc_preset: str
    fps_target: int
    resolution_scale: int
    disable_game_bar: bool = True
    hags: bool = True
    nvidia_reflex: bool = True
    background_services_reduction: int = 50

    def validate(self) -> None:
        if self.mode not in VALID_MODES:
            raise ValueError(f"Invalid mode: {self.mode}. Expected one of {sorted(VALID_MODES)}")
        if self.power_plan not in VALID_POWER_PLANS:
            raise ValueError(
                f"Invalid power plan: {self.power_plan}. Expected one of {sorted(VALID_POWER_PLANS)}"
            )
        if self.oc_preset not in VALID_OC_PRESETS:
            raise ValueError(
                f"Invalid OC preset: {self.oc_preset}. Expected one of {sorted(VALID_OC_PRESETS)}"
            )

        _validate_range("quality", self.quality, 0, 100)
        _validate_range("optimization_level", self.optimization_level, 0, 100)
        _validate_range("fps_target", self.fps_target, 30, 500)
        _validate_range("resolution_scale", self.resolution_scale, 50, 100)
        _validate_range(
            "background_services_reduction", self.background_services_reduction, 0, 100
        )


def _validate_range(name: str, value: int, minimum: int, maximum: int) -> None:
    if not (minimum <= value <= maximum):
        raise ValueError(f"{name}={value} out of range [{minimum}, {maximum}]")


def score_profile(profile: OptimizationProfile) -> Dict[str, int]:
    """
    Heuristic scoring model:
      - performance: better for gaming/FPS goals
      - quality: visual fidelity score
      - stability: likelihood of consistent behavior
      - efficiency: battery/noise/thermals friendliness
    """

    profile.validate()

    mode_bias = {
        "gaming": {"performance": 25, "quality": 5, "stability": 10, "efficiency": 0},
        "balanced": {"performance": 15, "quality": 10, "stability": 15, "efficiency": 15},
        "work": {"performance": 5, "quality": 10, "stability": 25, "efficiency": 25},
    }[profile.mode]

    oc_bias = {
        "stability": {"performance": 5, "stability": 20, "efficiency": 10},
        "balanced": {"performance": 15, "stability": 12, "efficiency": 8},
        "aggressive": {"performance": 25, "stability": 2, "efficiency": -8},
        "full_fidelity": {"performance": 12, "stability": 10, "efficiency": 2},
    }[profile.oc_preset]

    performance = (
        mode_bias["performance"]
        + int((100 - profile.quality) * 0.25)
        + int(profile.optimization_level * 0.35)
        + int((profile.fps_target - 60) * 0.06)
        + oc_bias["performance"]
        + (8 if profile.nvidia_reflex else 0)
    )

    quality = (
        mode_bias["quality"]
        + int(profile.quality * 0.7)
        + int(profile.resolution_scale * 0.2)
        + (8 if profile.oc_preset == "full_fidelity" else 0)
    )

    stability = (
        mode_bias["stability"]
        + int((100 - profile.optimization_level) * 0.2)
        + int((100 - profile.background_services_reduction) * 0.15)
        + oc_bias["stability"]
        + (5 if profile.power_plan == "balanced" else 0)
    )

    efficiency = (
        mode_bias["efficiency"]
        + (20 if profile.power_plan == "power_saver" else 0)
        + (8 if profile.power_plan == "balanced" else 0)
        - (10 if profile.power_plan == "ultimate_performance" else 0)
        + oc_bias["efficiency"]
        + int((100 - profile.fps_target) * 0.08)
    )

    return {
        "performance": _clamp(performance),
        "quality": _clamp(quality),
        "stability": _clamp(stability),
        "efficiency": _clamp(efficiency),
    }


def _clamp(value: int) -> int:
    return max(0, min(100, value))


def generate_action_plan(profile: OptimizationProfile) -> List[str]:
    profile.validate()
    scores = score_profile(profile)

    plan = [
        f"Mode: {profile.mode}",
        f"Power plan target: {profile.power_plan}",
        f"Overclock preset: {profile.oc_preset}",
        f"Fortnite quality slider: {profile.quality}/100",
        f"Optimization level: {profile.optimization_level}/100",
        f"FPS target: {profile.fps_target}",
        f"Resolution scale: {profile.resolution_scale}%",
    ]

    if profile.mode == "gaming":
        plan.append("Prioritize low-latency input path and reduce non-critical background tasks.")
    elif profile.mode == "work":
        plan.append("Prioritize stable clocks, lower fan noise, and predictable multitasking.")
    else:
        plan.append("Use balanced scheduler behavior with moderate process trimming.")

    if profile.optimization_level >= 80:
        plan.append("Apply deep startup/service pruning profile (review each service before disable).")
    elif profile.optimization_level >= 50:
        plan.append("Apply moderate optimization profile (telemetry/background reduction).")
    else:
        plan.append("Apply light optimization profile to preserve compatibility.")

    if profile.fps_target >= 240:
        plan.append("Cap frame pacing around 237-240 for competitive stability.")

    if profile.hags:
        plan.append("Enable Hardware-Accelerated GPU Scheduling (HAGS) if stable on your driver.")

    if profile.disable_game_bar:
        plan.append("Disable Xbox Game Bar overlays for reduced hook overhead.")

    plan.append(
        "Score summary -> "
        f"performance={scores['performance']}, quality={scores['quality']}, "
        f"stability={scores['stability']}, efficiency={scores['efficiency']}"
    )

    return plan


def generate_powershell_script(profile: OptimizationProfile) -> str:
    profile.validate()

    plan_map = {
        "power_saver": "a1841308-3541-4fab-bc81-f71556f20b4a",
        "balanced": "381b4222-f694-41f0-9685-ff5bb260df2e",
        "high_performance": "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c",
        # On some systems this may be hidden; script leaves a note.
        "ultimate_performance": "e9a42b02-d5df-448d-aa00-03f14749eb61",
    }

    lines = [
        "# Generated by AI Windows 11 Gaming/Work Optimizer prototype",
        "$ErrorActionPreference = 'Stop'",
        "",
        f"# Mode: {profile.mode}",
        f"# Game: {profile.game}",
        f"# OC Preset: {profile.oc_preset}",
        "",
        "Write-Host 'Applying power plan...'",
        f"powercfg /S {plan_map[profile.power_plan]}",
        "",
        "Write-Host 'Applying gaming UX settings...'",
    ]

    if profile.disable_game_bar:
        lines += [
            "reg add HKCU\\Software\\Microsoft\\GameBar /v AutoGameModeEnabled /t REG_DWORD /d 0 /f",
            "reg add HKCU\\Software\\Microsoft\\GameBar /v ShowStartupPanel /t REG_DWORD /d 0 /f",
        ]

    if profile.hags:
        lines += [
            "# HAGS: 2=enabled on supported systems",
            "reg add HKLM\\SYSTEM\\CurrentControlSet\\Control\\GraphicsDrivers /v HwSchMode /t REG_DWORD /d 2 /f",
        ]

    lines += [
        "",
        "Write-Host 'Reminder: Apply OC preset via your motherboard/GPU vendor utility.'",
        f"Write-Host 'Selected preset: {profile.oc_preset}'",
        "Write-Host 'Done. Reboot recommended.'",
    ]

    return "\n".join(lines) + "\n"


def save_profile_bundle(profile: OptimizationProfile, output_dir: Path) -> Dict[str, Path]:
    profile.validate()
    output_dir.mkdir(parents=True, exist_ok=True)

    profile_path = output_dir / "profile.json"
    plan_path = output_dir / "plan.txt"

    profile_payload = asdict(profile)
    profile_payload["scores"] = score_profile(profile)

    profile_path.write_text(json.dumps(profile_payload, indent=2), encoding="utf-8")
    plan_path.write_text("\n".join(generate_action_plan(profile)) + "\n", encoding="utf-8")

    return {"profile": profile_path, "plan": plan_path}
