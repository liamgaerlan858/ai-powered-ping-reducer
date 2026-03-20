# AI Windows 11 Gaming/Work Optimizer (Prototype)

This project provides a **local, scriptable optimizer prototype** for Windows 11 that lets you switch between:

- **Gaming mode**
- **Balanced mode**
- **Work mode**

It also includes Fortnite-focused tuning controls:

- Power plan presets
- Quality slider
- Optimization intensity slider
- Overclock presets (`stability`, `balanced`, `aggressive`, `full_fidelity`)
- FPS-vs-quality strategy recommendations

> ⚠️ This project **does not modify your OS automatically**.
> It generates plans and PowerShell snippets that you can review before applying.

## Quick start

```bash
python3 optimizer.py --help
```

### Example: Fortnite gaming profile

```bash
python3 optimizer.py apply \
  --mode gaming \
  --game fortnite \
  --quality 35 \
  --optimization-level 80 \
  --power-plan ultimate_performance \
  --oc-preset balanced \
  --fps-target 240 \
  --resolution-scale 90 \
  --generate-script output/apply_profile.ps1
```

This writes:

- A profile JSON in `output/`
- A recommended action plan in `output/`
- (Optional) a PowerShell script with safe, reviewable commands

## Core concepts

### Modes

- **gaming**: favors FPS, low latency, background process reduction
- **balanced**: moderate performance + efficiency
- **work**: favors stability, productivity app responsiveness, battery/noise behavior

### Fortnite controls

- `quality` (0-100): lower values = more competitive FPS tuning
- `optimization_level` (0-100): higher values = deeper optimization actions
- `fps_target`: optimization strategy for your monitor/goal
- `resolution_scale` (50-100)
- Optional toggles like `disable_game_bar`, `hags`, `nvidia_reflex`

### Overclock presets

- `stability`: conservative clocks/voltages
- `balanced`: moderate gains
- `aggressive`: performance-oriented
- `full_fidelity`: quality-focused, minimal latency compromise

## Safety notes

- Review generated scripts before running as Administrator.
- Overclocking can cause instability or hardware damage if done incorrectly.
- Some tweaks depend on your motherboard/GPU vendor tools.

## Project layout

- `optimizer.py` - CLI entry point
- `optimizer_core.py` - mode logic, recommendations, script generation
- `tests/test_optimizer.py` - basic behavior tests
