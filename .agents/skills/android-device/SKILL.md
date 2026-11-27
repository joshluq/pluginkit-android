---
name: android-device
description: Manages Android virtual devices (emulators), APK deployment, UI hierarchy inspection via layout dumps or Device Hub sidecar, coordinate resolution, ADB gestures, and declarative journey XML tests.
---
# Android Device & Emulator Skill

Provides CLI automation and operational procedures for managing Android execution environments, combining Antigravity's native **Android Device Hub** sidecar (`android` CLI) with deterministic headless Python scripts.

---

## 1. Execution Modes: Interactive Sidecar vs. Headless CLI

| Mode | When to Use | Primary Entrypoints |
|---|---|---|
| **Device Hub Sidecar** (`android-device-hub` / `android-cli`) | Live interactive mirroring, visual screen inspection, AVD creation/booting in the Antigravity UI pane. | `android emulator`, `android layout`, `android screen`, `android install --use-delta-install` |
| **Headless Python Toolchain** (`skills/android-device/scripts/`) | Automated QA gates, CI/headless runs, layout diffing, and declarative XML journey suites. | `device_runner.py`, `inspect_layout.py`, `run_journey.py` |

---

## 2. Integration with Lifecycle Roles (`AGENTS.md`)

- **Senior Android Developer**: Deploys incremental debug APKs (`install-app`), inspects Composable bounds/clipping, and smoke-tests before emitting `dev_to_qa_<id>.json`.
- **Android QA / Testing Engineer**: Runs declarative XML journeys (`run_journey.py`), verifies post-action state transitions (`inspect_layout.py dump --diff`), and audits `>= 48dp` accessibility touch targets.

---

## 3. Helper Scripts (`skills/android-device/scripts/`)

All scripts use the Python 3 standard library only, prefer the `android` CLI when available on `PATH`, and fall back automatically to `$ANDROID_HOME` / `%LOCALAPPDATA%\Android\Sdk` (`emulator` + `adb`).

### 3.1 `device_runner.py` — Environment, AVD Lifecycle & APK Deployment
```bash
# Discover SDK environment and connected devices
python skills/android-device/scripts/device_runner.py check-env

# List AVDs and boot headless emulator with boot-completion verification
python skills/android-device/scripts/device_runner.py list-avds
python skills/android-device/scripts/device_runner.py start-emulator --avd Pixel_10a --headless --timeout 120

# Delta-install debug APK, launch activity, and stop emulator when done
python skills/android-device/scripts/device_runner.py install-app --apk app/build/outputs/apk/debug/app-debug.apk --serial emulator-5554 --launch com.example.app/.MainActivity
python skills/android-device/scripts/device_runner.py stop-emulator --serial emulator-5554
```

### 3.2 `inspect_layout.py` — UI Hierarchy Dump, Diffing & Coordinate Lookup
```bash
# Full hierarchy dump or delta diff since previous dump
python skills/android-device/scripts/inspect_layout.py dump --serial emulator-5554 --pretty --output layout.json
python skills/android-device/scripts/inspect_layout.py dump --serial emulator-5554 --diff --output layout_diff.json

# Resolve element centroid [centerX, centerY] by visible text or resource ID
python skills/android-device/scripts/inspect_layout.py find --serial emulator-5554 --text "Save Profile"
python skills/android-device/scripts/inspect_layout.py find --serial emulator-5554 --resource-id "com.example.app:id/submit_button"

# Capture PNG screenshot
python skills/android-device/scripts/inspect_layout.py capture-screen --serial emulator-5554 --output screen.png
```

### 3.3 `run_journey.py` — Declarative XML E2E Journey Runner
```bash
# Execute XML journey against attached emulator or validate syntax in dry-run mode
python skills/android-device/scripts/run_journey.py --file tests/journeys/profile_update.xml --serial emulator-5554 --output report.json
python skills/android-device/scripts/run_journey.py --file tests/journeys/profile_update.xml --dry-run
```

---

## 4. Critical Interaction Rules

1. **Focus Before Text Input**: Confirm `"focused"` is present in the node's `"state"` array before `adb shell input text` (escape spaces as `%s`); otherwise tap `center` first.
2. **Controlled Swipes**: Pass `>= 500` ms as the 5th argument to `adb shell input swipe` to prevent fling overshoots.
3. **Settle Before Diffing**: Wait `1.5–3s` for coroutines/animations to settle before running `inspect_layout.py dump --diff`.
4. **Headless Flags**: Always pass `-no-window -no-audio -no-boot-anim -gpu swiftshader_indirect` in CI/background runs.

---

## 5. Detailed Schemas & Reference Guides

- [UI Layout JSON Node Properties & ADB Gestures](./references/interact.md)
- [Declarative Journey XML Schema & Verdict Format](./references/journeys.md)
