# Day 8: Nav2 tolerance tuning and robustness tests

## 1. Goal tolerance tightening (Station C benchmark)
Updated `xy_goal_tolerance` from `0.25 m` to `0.08 m` and `yaw_goal_tolerance` from `0.25 rad` to `0.08 rad` (~4.5 deg) in `nav2_params.yaml`.

| Metric | Day 7 (Default 25 cm / 14.3 deg) | Day 8 (Tuned 8 cm / 4.5 deg) | Improvement |
|---|---|---|---|
| **Position error (Gazebo)** | 18.9 cm | 10.3 cm | -8.6 cm (-45.5%) |
| **Yaw error (Gazebo)** | -3.6 deg | -0.6 deg | 3.0 deg closer to target |

## 2. Robustness tests

| Test scenario | Command / Action | Expected behavior | Observed status | Remarks |
|---|---|---|---|---|
| **Unmapped obstacle** | Spawned 0.5m box on global path toward Station A | Local costmap updates and robot replans around obstacle | SUCCEEDED | Clean dynamic replanning without collision (`obstacle_avoidance.png`) |
| **Goal inside obstacle** | Sent goal inside box at `(2.0, 1.0)` | Safe stop outside inflation zone or abort without collision | SUCCEEDED | Nav2 projected goal to nearest free cell outside box and stopped safely without collision |
| **Out-of-bounds goal** | Sent goal outside room walls at `(6.0, 6.0)` | Immediate abort (no valid path) | ABORTED | Planner safely aborted unreachable goal |
