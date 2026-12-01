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
| `v2/left_arm`, `v2/right_arm` | One OpenArm 2.0 arm |
| `v2/left_arm_with_pinch_gripper`, `v2/right_arm_with_pinch_gripper` | One OpenArm 2.0 arm with a pinch gripper |
| `v1/default_bimanual` | OpenArm 1.0 body and both arms with parallel-link grippers |
| `v1/default_single` | One OpenArm 1.0 arm with a parallel-link gripper |
| `v1/left_arm`, `v1/right_arm` | One OpenArm 1.0 arm |
| `v1/left_arm_with_parallel_link`, `v1/right_arm_with_parallel_link` | One OpenArm 1.0 arm with a parallel-link gripper |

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
| `use_fake_hardware` | `true` | Allow the preset's generic mock when no hardware file is supplied. |
| `hardware_config` | `""` | Path to the control package's YAML file. Its `systems` replace the preset's systems. |

### Hardware configuration

The description supplies component and joint definitions, limits, frames and nominal profiles. The control package chooses the hardware plugin, device connection, motor bindings and operating parameters. To generate a URDF for a driver, pass its configuration to the common or versioned Xacro entry:

```bash
xacro "$(ros2 pkg prefix --share openarm_description)/urdf/openarm.urdf.xacro" \
  robot_preset:=v1/default_single hardware_config:="$PWD/my_arm.yaml" > openarm.urdf
```

For the standard OpenArm driver, the V1/V2 real profiles and instructions for selecting a CAN device are in `openarm_bringup`. A direct Xacro caller migrating from `can_interface:=can3` sets the device in its driver profile. With no file, the common entry uses the preset's joint selection and a generic mock. Requesting real control with `use_fake_hardware:=false` requires a hardware file.

Each plugin defines the names and meaning of its system and joint parameters. The following example illustrates a custom plugin's configuration.

```yaml
systems:
  lab_arm:
    plugin: lab_hardware/ArmSystem   # default: mock_components/GenericSystem
    params: {transport_endpoint: lab_device}
    command_interfaces: [position]                      # default: position, velocity, effort
    state_interfaces: [position, velocity, effort]      # default: position, velocity, effort
    components:
      primary_arm:
        joints: [joint1, joint2, joint3, joint4, joint5, joint6, joint7]
        idx: [1, 2, 3, 4, 5, 6, 7]         # optional
        init_pos: default                  # optional
        control_gains: default             # optional
        joint_params:                      # optional
          channel: [1, 2, 3, 4, 5, 6, 7]
```

| Key | Written to the URDF as |
| --- | --- |
| `plugin` | `<hardware><plugin>` |
| `params` | `<hardware><param>`, unchanged |
| `command_interfaces`, `state_interfaces` | the interfaces of every joint in the system |
| `components.<name>.joints` | `<joint>` entries with full names; components are named as in the preset |
| `idx` | `<param name="idx">` on each joint; joints are ordered by `idx`. Without `idx` in a system, joints keep the listed order and get no `idx`. |
| `init_pos` | `initial_value` of the `position` state interface, from `control/initial_positions.yaml` |
| `control_gains` | joint parameters named as in `control/control_gains.yaml`, for example `kp` and `kd` |
| `joint_params` | joint parameters; each list holds one scalar per listed joint, and `null` skips that joint |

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

A component that cannot be described this way, such as a third-party model, keeps its own Xacro in its directory and adds a `component.xacro` file under `urdf/` (example: [ZED cam](assets/sensor/zed/urdf/component.xacro), [pinch_gripper](assets/end_effector/pinch_gripper/urdf/component.xacro)) as the entry point that connects it to the assembly. The entry point is found automatically and needs no registration. It defines one or both of these macros; a macro it does not define keeps the default behavior:

| Macro | Parameters | What it must do |
| --- | --- | --- |
| `describe_component` | `component_name component_cfg config_root options out_name` | Set the property named by `out_name` in the parent scope to a descriptor of the component: its root link, topology, model data and reference points. |
| `emit_component` | `component_desc component_runtime options` | Emit the links and joints of the component, including the joint that mounts it on the parent given in `component_runtime`. |

The entry point must contain only these macro definitions. The model itself stays in separate files, which the macros include, so that it does not affect other components.

In the ZED camera example, the [wrapper](assets/sensor/zed/urdf_wrapper/openarm_zed_wrapper.xacro) includes the external `zed_description` package, and `emit_component` calls that wrapper. `describe_component` resolves the camera name and describes its root link.

## Development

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
