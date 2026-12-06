# Usage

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
| `hardware_config` | `""` | Path to a hardware configuration that replaces the preset systems; see [Hardware configuration](ros2-control.md#hardware-configuration). |

[*] These are the effective defaults when neither an argument nor the preset specifies a value. The CAN arguments themselves default to an empty string (`""`), which preserves the preset settings. Priority: explicit argument → preset system setting → value shown above. They apply when `use_fake_hardware:=false`.

## Single components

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

For a standalone component, RViz starts at the `view` in its optional `config/preview.yaml`. The offscreen renderer uses that direction for both the component overview and individual link images. Both the display launch and the renderer use `config` as the component default. See the [component preview settings](components.md#configpreviewyaml) and the [ZED example](../assets/sensor/zed/config/preview.yaml).
