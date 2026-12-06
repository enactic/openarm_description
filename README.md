# Robot Description files for OpenArm

This package contains the Xacro, configuration and mesh files that generate OpenArm URDFs (Unified Robot Description Format) for OpenArm 1.0, OpenArm 2.0 and OpenArm Cell. See the [documentation](https://docs.openarm.dev/api-reference/description) for details.

## Installation

Clone this repository into a ROS 2 workspace and build it (Jazzy example):

```bash
source /opt/ros/jazzy/setup.bash
cd ~/ros2_ws/src
git clone https://github.com/enactic/openarm_description.git
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -y
colcon build --packages-select openarm_description
source install/setup.bash
```

## Robot presets

A preset is a YAML file under `presets/` that lists the components of a robot and how they are connected. It is selected with `robot_preset:=<group>/<name>`.

| Preset | Robot |
| --- | --- |
| `v2/default_bimanual` | OpenArm 2.0 body, both arms with pinch grippers and the body camera (default) |
| `v2/cell_bimanual` | OpenArm Cell with its lifter, both arms with pinch grippers and the body camera |
| `v2/left_arm_with_pinch_gripper`, `v2/right_arm_with_pinch_gripper` | One OpenArm 2.0 arm with a pinch gripper |
| `v1/default_bimanual` | OpenArm 1.0 body and both arms with parallel-link grippers |
| `v1/default_single` | One OpenArm 1.0 arm with a parallel-link gripper |
| `v1/left_arm_with_parallel_link` | Left OpenArm 1.0 arm with a parallel-link gripper |

To describe your own robot, copy a preset to a new file in the same directory, edit it and pass its name as `robot_preset`.

## Usage

Preview a preset in RViz with a joint state GUI:

```bash
ros2 launch openarm_description display_openarm.launch.py robot_preset:=v2/default_bimanual
```

Generate a URDF:

```bash
xacro $(ros2 pkg prefix openarm_description)/share/openarm_description/urdf/openarm.urdf.xacro \
  robot_preset:=v2/default_bimanual > openarm.urdf
```

`urdf/openarm.urdf.xacro` accepts the following arguments:

| Argument | Default | Description |
| --- | --- | --- |
| `robot_preset` | `v2/default_bimanual` | Preset to generate. |
| `emit_grasp_frame` | `false` | Add a grasp frame to each end effector. |
| `ros2_control` | `true` | Emit the `ros2_control` section. |
| `use_fake_hardware` | `true` | Use mock hardware instead of the real hardware interface. |
| `fake_sensor_commands` | `false` | Enable fake sensor commands on the mock hardware. |
| `can_interface` | `can0` [*] | Override the standalone system CAN interface. |
| `left_can_interface` | `can1` [*] | Override the left-arm CAN interface. |
| `right_can_interface` | `can0` [*] | Override the right-arm CAN interface. |
| `can_fd` | `true` [*] | Override CAN FD mode; `false` selects classic CAN. |
| `hardware_config` | `""` | Path to a hardware configuration that replaces the preset systems; see [Hardware configuration](#hardware-configuration). |

[*] These are the effective defaults when neither an argument nor the preset specifies a value. The CAN arguments themselves default to an empty string (`""`), which preserves the preset settings. Priority: explicit argument → preset system setting → value shown above. They apply when `use_fake_hardware:=false`.

### Hardware configuration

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

Both preset systems and external systems use the component's `init_pos` group to populate the position state interface's `initial_value`. Omitted joints and components without a selected group start with a declared value of zero. Each hardware plugin determines how it uses this value.

A group in `control_gains.yaml` or `initial_positions.yaml` can set `if_sim: true` alongside its joint entries. Selecting it requires `if_sim: true` on the same system. Unmarked groups are available to all systems. In `joint_dynamics.yaml`, the same flag records the intended use of a component profile.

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

Keys other than these are ignored, so the calling package can keep its own settings in the same file. Parameter values are written as strings.

### Single components

Preview one component on its own by passing its `type/product` identifier instead of a preset:

```bash
ros2 launch openarm_description display_openarm.launch.py component:=end_effector/pinch_gripper
```

Generate the URDF of a single component:

```bash
xacro $(ros2 pkg prefix openarm_description)/share/openarm_description/urdf/component.urdf.xacro \
  component:=end_effector/pinch_gripper > pinch_gripper.urdf
```

`component` and `robot_preset` cannot be combined. Both commands accept a component `config` as a Python dict literal, for example `component:=sensor/zed config:="{'camera_model': 'zedm'}"`, and `emit_grasp_frame:=true` for an end effector.

An optional `config/preview.yaml` in the component directory is read only by the launch preview: `view` sets the initial RViz view and `config` is the default component config when `config:=` is not given (example: [ZED](assets/sensor/zed/config/preview.yaml)). Presets never read it.

## Compatibility with earlier versions

To preview a bare arm, use `component:=arm/openarm_v1.0` or `component:=arm/openarm_v2.0` with the display launch or the [single-component Xacro entry](#single-components). These replace the `v1/left_arm`, `v1/right_arm`, `v2/left_arm` and `v2/right_arm` preview presets. The standalone model uses the component's native joint names and handedness. Use a custom preset for a mirrored bare arm, side-specific names or a control system.

For the V1 right arm with the parallel gripper, use `v1/default_single` in place of `v1/right_arm_with_parallel_link`. Downstream configurations should use the `openarm_` prefix, the `openarm_hardware_interface` system and the `can_interface` argument for this preset.

The presets moved from `assets/robot/openarm_v*/config/robot_presets/` to `presets/v1/` and `presets/v2/`. The previous preset directories are symbolic links to the new ones. The V1/V2 Xacro entry points remain at their previous paths.

Arm assets now live under `assets/arm/openarm_v*/`, with YAML files directly in `config/` and meshes in `meshes/`. In custom presets, replace arm components using `type: robot` and `config: arm` with `type: arm` and `config: null`; update any direct references to the old arm asset paths.

If a symlink build fails because an existing install contains real `robot_presets` directories where symlinks are now expected, remove this package's build and install directories and build again:

```bash
cd ~/ros2_ws
rm -rf build/openarm_description install/openarm_description
colcon build --packages-select openarm_description --symlink-install
source install/setup.bash
```

## Components with their own Xacro

Each component of a preset is a directory `assets/<type>/<product>/`, found from the `type` and `product` fields. The component types are `arm`, `body`, `end_effector`, `sensor` and `accessory`. For example, `type: arm` and `product: openarm_v2.0` select `assets/arm/openarm_v2.0/`.

The preset's `config` field is a mapping of component-specific parameters, or `null` when none are needed. It does not select a directory. The loader passes it to the component, which interprets and validates its own fields; for example, ZED reads `config.camera_model` and `config.camera_name`.

By default a component needs no Xacro. Its links, joints, meshes and inertials are generated from the YAML files in its `config/` directory, and it is attached to its parent with a fixed mounting joint.

A component exposes the frames that other components attach to in `config/struct/reference_points.yaml`. A mounting reference point also records `outward_axis`: the axis of its frame that points from the parent's mating surface into the mounted component, one of `+x`, `-x`, `+y`, `-y`, `+z` or `-z`. For example, `body/v2.0` declares `+y` on `left_arm_mount_point` and `-y` on `right_arm_mount_point`, and `arm/openarm_v2.0` declares `-z` on `ee_mount_point`. A spacer or adapter inserted at that point extends along this axis. Expansion ignores the field; the model tests require it on every reference point a shipped preset mounts on.

A component that cannot be described this way, such as a third-party model, keeps its own Xacro in its directory and adds a `component.xacro` file under `urdf/` (example: [ZED cam](assets/sensor/zed/urdf/component.xacro), [pinch_gripper](assets/end_effector/pinch_gripper/urdf/component.xacro)) as the entry point that connects it to the assembly. The entry point is found automatically and needs no registration. It defines one or both of these macros; a macro it does not define keeps the default behavior:

| Macro | Parameters | What it must do |
| --- | --- | --- |
| `describe_component` | `component_name component_cfg config_root options out_name` | Set the property named by `out_name` in the parent scope to a descriptor of the component: its root link, topology, model data and reference points. |
| `emit_component` | `component_desc component_runtime options` | Emit the links and joints of the component, including the joint that mounts it on the parent given in `component_runtime`. |

The entry point must contain only these macro definitions. The model itself stays in separate files, which the macros include, so that it does not affect other components.

In the ZED camera example, the [wrapper](assets/sensor/zed/urdf_wrapper/openarm_zed_wrapper.xacro) includes the external `zed_description` package, and `emit_component` calls that wrapper. `describe_component` resolves the camera name and describes its root link.

## Development

To add a device or mount an existing one in a preset, follow the [OpenArm component integration skill](.agents/skills/openarm-add-component/SKILL.md). It covers component layout, upstream asset licensing, mesh checks and previewing the assembled model.

See [dev/README.md](dev/README.md) for how to test and release.

## Related links

- 📚 Read the [documentation](https://docs.openarm.dev/api-reference/description)
- 💬 Join the community on [Discord](https://discord.gg/FsZaZ4z3We)
- 📬 Contact us through <openarm@enactic.ai>

## License

[Apache License 2.0](LICENSE.txt)

Copyright 2025 Enactic, Inc.

## Code of Conduct

All participation in the OpenArm project is governed by our
[Code of Conduct](CODE_OF_CONDUCT.md).
