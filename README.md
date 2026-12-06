# hr-robot

Humanoid Robot (HR) software workspace — ROS 2 **Humble** on the Jetson Orin Nano Super for Phase 1 (head and neck).

Current engineering set, aligned to Build Plan v5, BOM Rev 1, and the Phase 1 wiring diagram. Superseded drafts have been removed.

| Doc | Markdown | Word |
| --- | --- | --- |
| System requirements | [`docs/HR-SRS-SYS-v1.0.md`](docs/HR-SRS-SYS-v1.0.md) | [`docs/HR-SRS-SYS-v1.0.docx`](docs/HR-SRS-SYS-v1.0.docx) |
| Software requirements | [`docs/HR-SRS-SW-v2.0.md`](docs/HR-SRS-SW-v2.0.md) | [`docs/HR-SRS-SW-v2.0.docx`](docs/HR-SRS-SW-v2.0.docx) |
| Architecture | [`docs/HR-SAD-v2.0.md`](docs/HR-SAD-v2.0.md) | [`docs/HR-SAD-v2.0.docx`](docs/HR-SAD-v2.0.docx) |
| Software design | [`docs/HR-SDD-v1.0.md`](docs/HR-SDD-v1.0.md) | [`docs/HR-SDD-v1.0.docx`](docs/HR-SDD-v1.0.docx) |
| Interfaces | [`docs/HR-ICD-v2.0.md`](docs/HR-ICD-v2.0.md) | [`docs/HR-ICD-v2.0.docx`](docs/HR-ICD-v2.0.docx) |
| Test plan | [`docs/HR-TEST-SW-v2.0.md`](docs/HR-TEST-SW-v2.0.md) | [`docs/HR-TEST-SW-v2.0.docx`](docs/HR-TEST-SW-v2.0.docx) |
| Safety | [`docs/HR-SAFE-v2.0.md`](docs/HR-SAFE-v2.0.md) | [`docs/HR-SAFE-v2.0.docx`](docs/HR-SAFE-v2.0.docx) |
| Bill of materials | [`docs/HR-BOM-v1.0.md`](docs/HR-BOM-v1.0.md) | [`docs/HR-BOM-v1.0.docx`](docs/HR-BOM-v1.0.docx) |
| Supplier register | [`docs/HR-SUP-v1.0.md`](docs/HR-SUP-v1.0.md) | [`docs/HR-SUP-v1.0.docx`](docs/HR-SUP-v1.0.docx) |

## What you get

| Piece | Purpose |
| --- | --- |
| `src/` | ROS 2 Humble colcon workspace |
| `docker/` | Dev container image (Humble + build tools) |
| `docs/` | SRS and branch rules |
| `.github/` | PR template + CI build workflow |

## Quick start (Docker — recommended on Windows)

Prerequisites: [Docker Desktop](https://www.docker.com/products/docker-desktop/) with WSL2 backend.

```bash
# From repo root
docker compose build
docker compose run --rm hr-dev
```

Inside the container:

```bash
cd /ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
ros2 launch hr_bringup bringup.launch.py
```

## Native build (Linux / WSL2 with ROS 2 Humble)

```bash
source /opt/ros/humble/setup.bash
cd /path/to/hr-robot
rosdep update
rosdep install --from-paths src -y --ignore-src
colcon build --symlink-install
source install/setup.bash
```

## Workspace layout

```text
hr-robot/
  src/
    hr_msgs/          # shared messages / interfaces
    hr_bringup/       # launch + config entrypoint
    hr_balance_jetson/# Jetson-side balance outer loop (stub)
  docker/
    Dockerfile
    docker-compose.yml
  docs/
    HR-SRS-SYS-v1.0.md
    HR-SRS-SW-v2.0.md
    HR-SAD-v2.0.md
    HR-SDD-v1.0.md
    HR-ICD-v2.0.md
    HR-TEST-SW-v2.0.md
    HR-SAFE-v2.0.md
    HR-BOM-v1.0.md
    HR-SUP-v1.0.md
    BRANCH_RULES.md
```

## Branch rules (summary)

- Default branch: `main` (protected).
- Work on `feature/*` or `fix/*`; open a PR into `main`.
- Require CI (`colcon build`) to pass before merge.
- Full policy: [`docs/BRANCH_RULES.md`](docs/BRANCH_RULES.md).

## Packages (v0.1 stubs)

| Package | Control level | Notes |
| --- | --- | --- |
| `hr_msgs` | System | Shared messages. Phase 1 adds the head topics in HR-SRS-SW v2.0 |
| `hr_bringup` | System | Launch entrypoint |
| `hr_balance_jetson` | Jetson | Earlier balance stub. Not part of the Phase 1 head launch |

Phase 1 runs on the Jetson Orin Nano Super. Neck motors use the CAN interface in HR-ICD v2.0.

## Create / connect GitHub remote

If this folder is not yet on GitHub:

```bash
# Install GitHub CLI, then:
gh auth login
gh repo create hr-robot --private --source=. --remote=origin --push
```

Then apply branch protection (see `docs/BRANCH_RULES.md`).

## License

Internal engineering — all rights reserved until otherwise stated.
