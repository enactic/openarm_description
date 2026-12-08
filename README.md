# Robot Description files for OpenArm

This package contains the Xacro, configuration and mesh files that generate OpenArm URDFs (Unified Robot Description Format) for OpenArm 1.0, OpenArm 2.0 and OpenArm Cell. See the [usage guide](docs/usage.md) for commands. See also the [documentation site](https://docs.openarm.dev/api-reference/description/) (being updated).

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
| [`v2/default_bimanual`](presets/v2/default_bimanual.yaml) | OpenArm 2.0 body, both arms with pinch grippers and the body camera (default) |
| [`v2/cell_bimanual`](presets/v2/cell_bimanual.yaml) | OpenArm Cell with its lifter, both arms with pinch grippers and the body camera |
| [`v2/left_arm_with_pinch_gripper`](presets/v2/left_arm_with_pinch_gripper.yaml), [`v2/right_arm_with_pinch_gripper`](presets/v2/right_arm_with_pinch_gripper.yaml) | One OpenArm 2.0 arm with a pinch gripper |
| [`v1/default_bimanual`](presets/v1/default_bimanual.yaml) | OpenArm 1.0 body and both arms with parallel-link grippers |
| [`v1/default_single`](presets/v1/default_single.yaml) | One OpenArm 1.0 arm with a parallel-link gripper |
| [`v1/left_arm_with_parallel_link`](presets/v1/left_arm_with_parallel_link.yaml) | Left OpenArm 1.0 arm with a parallel-link gripper |

The [preview site](https://enactic.github.io/openarm_description/) shows an image of each preset and component.

To describe your own robot, copy a preset to a new file in the same directory, edit it and pass its name as `robot_preset`.

### Examples

| Preset | Robot |
| --- | --- |
| [`example/mobile_bimanual_example`](presets/example/mobile_bimanual_example.yaml) | OpenArm 2.0 arms on an example mobile base and lift column |

## Usage

Preview a preset in RViz with a joint state GUI:

```bash
ros2 launch openarm_description display_openarm.launch.py robot_preset:=v2/default_bimanual
```

Generate a URDF:

```bash
xacro "$(ros2 pkg prefix openarm_description)/share/openarm_description/urdf/openarm.urdf.xacro" \
  robot_preset:=v2/default_bimanual > openarm.urdf
```

## Documentation

| I want to… | Read |
| --- | --- |
| Launch a preview, generate a URDF, see the Xacro arguments or preview a single component | [Usage](docs/usage.md) |
| Add a new part (bracket, gripper, sensor…) and mount it | [Adding a component](docs/adding-a-component.md) |
| Write or edit a preset | [Robot presets](docs/presets.md) |
| Understand component types and directory layout | [Components](docs/components.md) |
| Configure `ros2_control` systems, `hardware_config` or gain units | [ros2_control](docs/ros2-control.md) |
| Upgrade custom presets or fix a symlink build | [Compatibility with earlier versions](docs/migration.md) |
| Open a pull request | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Development

To add a device or mount an existing one in a preset, follow [Adding a component](docs/adding-a-component.md) and the checklist in [CONTRIBUTING.md](CONTRIBUTING.md). Coding agents can use the [OpenArm component integration skill](.agents/skills/openarm-add-component/SKILL.md). It covers component layout, upstream asset licensing, mesh checks and previewing the assembled model.

See [dev/README.md](dev/README.md) for how to test and release.

## Related links

- 📚 Read the [documentation](https://docs.openarm.dev/api-reference/description/) (being updated)
- 💬 Join the community on [Discord](https://discord.gg/FsZaZ4z3We)
- 📬 Contact us through <openarm@enactic.ai>

## License

[Apache License 2.0](LICENSE.txt)

Copyright 2025 Enactic, Inc.

## Code of Conduct

All participation in the OpenArm project is governed by our
[Code of Conduct](CODE_OF_CONDUCT.md).
