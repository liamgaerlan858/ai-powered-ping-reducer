from pathlib import Path

from optimizer_core import (
    OptimizationProfile,
    generate_action_plan,
    generate_powershell_script,
    save_profile_bundle,
    score_profile,
)


def _sample_profile() -> OptimizationProfile:
    return OptimizationProfile(
        mode="gaming",
        game="fortnite",
        quality=30,
        optimization_level=80,
        power_plan="ultimate_performance",
        oc_preset="balanced",
        fps_target=240,
        resolution_scale=90,
        disable_game_bar=True,
        hags=True,
        nvidia_reflex=True,
        background_services_reduction=70,
    )


def test_scores_are_bounded():
    scores = score_profile(_sample_profile())
    assert set(scores.keys()) == {"performance", "quality", "stability", "efficiency"}
    assert all(0 <= v <= 100 for v in scores.values())


def test_plan_contains_mode_and_summary():
    plan = generate_action_plan(_sample_profile())
    joined = "\n".join(plan)
    assert "Mode: gaming" in joined
    assert "Score summary ->" in joined


def test_profile_bundle_and_script(tmp_path: Path):
    profile = _sample_profile()
    bundle = save_profile_bundle(profile, tmp_path)
    assert bundle["profile"].exists()
    assert bundle["plan"].exists()

    script = generate_powershell_script(profile)
    assert "powercfg /S" in script
    assert "HwSchMode" in script
