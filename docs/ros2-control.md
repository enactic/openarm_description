# ros2_control

The `systems` section of a preset and the launch arguments that affect it are described in [Robot presets](presets.md#systems). This page covers replacing those systems from another package, and the parameter files the systems select.

## Hardware configuration

`hardware_config:=<file>` lets another package define the `ros2_control` systems of a preset. The file's `systems` replace the preset's, so it decides how joints are grouped, which plugin each system uses and which parameters it receives. `use_fake_hardware`, `fake_sensor_commands` and the built-in hardware defaults are not used, and the CAN arguments cannot be combined with it.

```yaml
systems:
  MujocoSystem:
    if_sim: true
    plugin: mujoco_ros2_control/MujocoSystemInterface   # default: mock_components/GenericSystem
    params: {mujoco_model: /path/to/scene.xml, initial_keyframe: home}
    command_interfaces: [position]                      # default: position, velocity, effort
    state_interfaces: [position, velocity, effort]      # default: position, velocity, effort
    components:
      primary_arm:
        joints: [joint1, joint2, joint3, joint4, joint5, joint6, joint7]
        idx: [1, 2, 3, 4, 5, 6, 7]         # optional
        init_pos: default                  # optional
        control_gains: mujoco              # optional
        joint_params:                      # optional
          can_id: [1, 2, 3, 4, 5, 6, 7]
```

| Key | Written to the URDF as |
| --- | --- |
| `if_sim` | Used during expansion to allow simulation-only parameter groups for this system. Defaults to `false`. |
| `plugin` | `<hardware><plugin>` |
| `params` | `<hardware><param>`, unchanged |
| `command_interfaces`, `state_interfaces` | the interfaces of every joint in the system |
| `components.<name>.joints` | `<joint>` entries with full names; components are named as in the preset |
| `idx` | `<param name="idx">` on each joint; joints are ordered by `idx`. Without `idx` in a system, joints keep the listed order and get no `idx`. |
| `init_pos` | `initial_value` of the `position` state interface, from `control/initial_positions.yaml` |
| `control_gains` | joint parameters named as in `control/control_gains.yaml`, for example `kp` and `kd` |
| `joint_params` | joint parameters; each list holds one scalar per listed joint, and `null` skips that joint |

A group in `control_gains.yaml` or `initial_positions.yaml` can set `if_sim: true` alongside its joint entries. Selecting it requires `if_sim: true` on the same system. Unmarked groups are available to all systems. In `joint_dynamics.yaml`, the same flag records the intended use of a component profile.

Keys other than these are ignored, so the calling package can keep its own settings in the same file. Parameter values are written as strings.

## Initial positions

With `ros2_control:=true`, both preset systems and external systems resolve each component's `init_pos` group from `control/initial_positions.yaml`. The selected value is written to the joint's `position` state interface as `initial_value`. A bound joint omitted from the group, or a component with no selected group, gets zero. An external file supplies the entire system list, including these selections.

The ROS 2 mock system uses the value as its starting position feedback. Each hardware plugin determines how it initializes its state. A motion command is a separate operation. The RViz display launch uses the preset's group for its joint sliders, including when `ros2_control:=false`.

## Gain units

Gain units default to the joint coordinate: `kp` and `kd` use `N*m/rad` and `N*m*s/rad` for rotational joints, or `N/m` and `N*s/m` for prismatic joints.
When a gain uses a different unit, record it in the joint's optional `unit` mapping. For example, the V1 parallel gripper's prismatic `joint2` uses motor-angle gains on hardware:

```yaml
default:
  joint2:
    kp: 5.0
    kd: 0.1
    unit: {kp: N*m/rad, kd: N*m*s/rad}
```

Xacro emits the stored gain values without converting them or exporting the unit metadata.
