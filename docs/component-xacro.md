# Components with their own Xacro

A component that cannot be described by its YAML files alone (see [Components](components.md)), such as a third-party model, keeps its own Xacro in its directory and adds a `component.xacro` file under `urdf/` (example: [ZED cam](../assets/sensor/zed/urdf/component.xacro), [pinch_gripper](../assets/end_effector/pinch_gripper/urdf/component.xacro)) as the entry point that connects it to the assembly. The entry point is found automatically and needs no registration. It defines one or both of these macros; a macro it does not define keeps the default behavior:

| Macro | Parameters | What it must do |
| --- | --- | --- |
| `describe_component` | `component_name component_cfg config_root options out_name` | Set the property named by `out_name` in the parent scope to a descriptor of the component: its root link, topology, model data and reference points. |
| `emit_component` | `component_desc component_runtime options` | Emit the links and joints of the component, including the joint that mounts it on the parent given in `component_runtime`. |

The entry point must contain only these macro definitions. The model itself stays in separate files, which the macros include, so that it does not affect other components.

If the adapter creates a mounting joint, set `mount_joint_name` in its component descriptor to the name it emits. Assembly checks this name when the mount joint is present.

In the ZED camera example, the [wrapper](../assets/sensor/zed/urdf_wrapper/openarm_zed_wrapper.xacro) includes the external `zed_description` package, and `emit_component` calls that wrapper. `describe_component` resolves the camera name and describes its root link.
