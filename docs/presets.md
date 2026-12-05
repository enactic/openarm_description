# Robot presets

A preset is a YAML file under `presets/` that lists the components of a robot and how they are connected. It is selected with `robot_preset:=<group>/<name>`. The shipped presets are listed in the [README](../README.md#robot-presets).

To describe your own robot, copy a preset to a new file in the same directory, edit it and pass its name as `robot_preset`. A new file is visible only after you build the workspace again. [Adding a component](adding-a-component.md#step-5-mount-it-in-a-preset) walks through an example. [CONTRIBUTING.md](../CONTRIBUTING.md#choose-the-preset-directory) says which directory a new preset belongs in.

The field descriptions below follow the code in `assets/common/` (`robot.xacro`, `validation.xacro`, `assembly.xacro`, `components.xacro`, `ros2_control.xacro`) and `launch/display_openarm.launch.py`.

## Layout

```yaml
robot:                      # the robot as a whole
  name: openarm_v20
  root_frame: world
  components: [primary_arm, primary_arm_end_effector]

primary_arm:                # one entry per component instance, keyed by instance name
  type: arm
  product: openarm_v2.0
  ...
primary_arm_end_effector:
  ...

systems:                    # optional: ros2_control systems
  ...
preview:                    # optional: RViz camera for display_openarm.launch.py
  ...
```

An instance name is any top-level key other than `robot`, `systems` and `preview`. It is used by `robot.components`, by `connection.attach_to` of other instances and by `systems`.

## `robot`

| Field | Required | Description |
| --- | --- | --- |
| `name` | yes | Non-empty string, written as the URDF `<robot name>`. |
| `root_frame` | yes | Name of the URDF root link, for example `world` or `base_footprint` (`example/mobile_bimanual_example`). |
| `components` | yes | List of instance names to build. Order does not matter for attachment. |

Rules checked when the preset is expanded:

- Every name in `components` must have an entry, and a name may appear only once.
- At least one listed instance must be enabled.
- Exactly one enabled instance must be a **root**: an instance without `connection.attach_to`.
- An instance that has an entry but is **not listed** is ignored. This is not an error unless an enabled instance attaches to it.

## Instance entries

| Field | Required | Type | Default | Description |
| --- | --- | --- | --- | --- |
| `type` | yes | string | | One of `arm`, `body`, `end_effector`, `sensor`, `accessory`. With `product`, selects `assets/<type>/<product>/`. See [Components](components.md). |
| `product` | yes | string | | Directory name under `assets/<type>/`. |
| `enabled` | yes | bool | | `false` keeps the entry but does not build it. Nothing may attach to a disabled instance. The single-arm presets use this to keep unused entries, for example `secondary_arm` in `v2/right_arm`. |
| `config` | yes | mapping or `null` | | Options passed to the component. Use `null` for components that take none. Only components with their own Xacro read it, for example `sensor/zed`: `config: {camera_name: openarm_body_zed, camera_model: zedm}`. |
| `inertials` | for YAML components | string | | Profile name: reads `config/inertials/<name>.yaml`. Every shipped product has `nominal`. Components with their own Xacro may ignore it (`body_camera` in `v2/default_bimanual` omits it). |
| `prefix` | no | string | `""` | Prepended to every link, joint and emitted reference-frame name of this instance. It must keep names unique across the robot; a collision fails with ``link name `...` is produced by `A` and `B` ``. |
| `connection` | no | mapping | root at `root_frame` | Where the instance is mounted. See [`connection`](#connection). |
| `visuals` | no | string | `default` | Geometry group in `config/link/visuals.yaml`. |
| `collisions` | no | string | `default` | Geometry group in `config/link/collisions.yaml`. For example, `arm/openarm_v2.0` also has `split_isaac` and `body/v1.0` has `single_symp`. |
| `joint_dynamics` | no | string | none | Group in `config/joint/joint_dynamics.yaml`. It is passed to tools that read the component descriptions; it is not written to the URDF. |
| `reflect` | no | mapping | `{x: 1, y: 1, z: 1}` | Mirror the instance. See [`reflect`](#reflect). |
| `limit_override_joints` | no | mapping | `{}` | Replace joint limits. See [Joint overrides](#joint-overrides). |
| `origin_override_joints` | no | mapping | `{}` | Replace joint origins. See [Joint overrides](#joint-overrides). |

A missing `type`, `product`, `enabled`, `config` or `inertials` fails with a message that names the instance and the field.

### `connection`

| Field | Description |
| --- | --- |
| `attach_to` | Instance name of the parent. Omit it, or set `null`, only on the root instance. |
| `parent_reference_point` | Key of a reference point in the parent product's `config/struct/reference_points.yaml`. Requires `attach_to`. |
| `parent` | A link name in the generated URDF, used verbatim. Cannot be combined with `parent_reference_point`. |
| `origin` | Pose of this instance's root link relative to the mount point. `x`, `y`, `z` in metres and `roll`, `pitch`, `yaw` in radians; missing keys and `null` count as `0`. |

Where the instance is mounted:

| Fields set | Mounted on |
| --- | --- |
| no `attach_to` (root) | `parent`, or `robot.root_frame` if `parent` is not set, at `origin`. |
| `attach_to` + `parent_reference_point` | The reference point on the parent, then offset by `origin`. This is the usual case. |
| `attach_to` + `parent` | The named link, at `origin`. |
| `attach_to` only | The parent's first link if the parent is a `body`, otherwise its **last** link, at `origin`. For a gripper the last link can be a finger, so prefer a reference point. |

Examples, all in `presets/v2/default_bimanual.yaml`:

```yaml
body:                               # root: mounted on world
  connection:
    parent: world
    origin: {x: 0.0, y: 0.0, z: 0.0, roll: 0.0, pitch: 0.0, yaw: 0.0}

primary_arm_end_effector_camera:    # on a reference point of the gripper
  connection:
    attach_to: primary_arm_end_effector
    parent_reference_point: camera_mount_point

body_camera:                        # on a reference point, with an offset
  connection:
    attach_to: body_camera_mount
    parent_reference_point: camera_mount_point
    origin: {x: 0.00119247, y: -0.007723415, z: 0.00008746, roll: 0.0, pitch: 0.0, yaw: 0.0}
```

Nothing prevents two instances from using the same mount point; check that the point you use is free.

Errors from this section are listed in [Adding a component](adding-a-component.md#common-errors).

### `reflect`

Mirrors an instance across one plane, to build a left part from a right part. `x`, `y` and `z` are each `1` or `-1`, and at most one may be `-1`. Mirroring negates the mesh scale on that axis and mirrors origins, axes, inertia products and, where needed, joint limits.

`include` limits mirroring to some of the instance's links, joints and reference points, by key. Each list defaults to all of them. Use it when parts of the asset are already modelled as left/right variants. For example, `primary_arm` in `presets/v2/default_bimanual.yaml`:

```yaml
reflect:
  x: 1
  y: -1
  z: 1
  include:
    links: [base_link, link1, link2, link5, link6, link7]
    joints: [joint1, joint2, joint3, joint5, joint6, joint7]
    reference_points: [ee_mount_point]
```

A child attached to a reference point of a mirrored parent is placed at the mirrored point if that point is included. The child itself is mirrored only if it has its own `reflect`.

For the same part mounted on both sides, first try two plain mounting poses; use `reflect` only when the part itself is handed.

### Joint overrides

Advanced. Replace values from the product's `config/joint/` files for this instance only. Keys are joint keys of the product; an unknown key fails with ``Unknown joint override on component `...` ``.

```yaml
# presets/v1/default_bimanual.yaml, primary_arm
origin_override_joints:
  joint2: {x: 0.0, y: 0.0, z: 0.06, roll: 1.57079632679, pitch: 0, yaw: 0}
limit_override_joints:
  joint2: {lower: -0.17453267320510335, upper: 3.3161253267948965, velocity: 16.754666, effort: 40}
```

Both mappings use the format of the corresponding joint file entry without the `origin:` or `limit:` level (see [Components](components.md#joint-files)).

## `systems`

Optional. Each key is a `ros2_control` system name; each system binds joints of instances in this preset.

```yaml
systems:
  openarm_left_hardware_interface:
    components:
      primary_arm:
        joints: [joint1, joint2, joint3, joint4, joint5, joint6, joint7]
        idx: [1, 2, 3, 4, 5, 6, 7]
        control_gains: default
        init_pos: default
```

| Field | Required | Description |
| --- | --- | --- |
| `components.<instance>.joints` | yes | Joint **keys** of that instance. Commanded joints cannot be fixed or mimic joints. A joint may belong to only one system. |
| `components.<instance>.idx` | yes | One non-negative integer per joint, unique within the system. Joints are ordered by `idx`. |
| `components.<instance>.control_gains` | no | Group in the product's `config/control/control_gains.yaml`. |
| `components.<instance>.init_pos` | no | Named group in the product's `config/control/initial_positions.yaml`, e.g. `folded`. |
| `plugin` | no | Hardware plugin used with `use_fake_hardware:=false`. |
| `params` | no | Hardware parameters, written as `<param>`. |
| `command_interfaces`, `state_interfaces` | no | Default `[position, velocity, effort]` each. |
| `if_sim` | no | Allows selecting simulation-only groups. See [ros2_control](ros2-control.md). |

Instances that are not enabled are skipped.

How the preset systems are written depends on the launch arguments:

- `use_fake_hardware:=true` (the default): every system uses `mock_components/GenericSystem`. Xacro still validates selected gain profiles, but it does not translate them into OpenArmHW motor parameters for this plugin.
- `use_fake_hardware:=false`: `plugin` is required. The systems named `openarm_hardware_interface`, `openarm_left_hardware_interface` and `openarm_right_hardware_interface` default to `openarm_hardware/OpenArmHW` with CAN settings (see [Usage](usage.md)). For `OpenArmHW`, a compatibility path writes the selected `control_gains` as hardware-level parameters in `<hardware>`: `kp1`…`kp7` and `kd1`…`kd7` for the arm, `kp_hand` and `kd_hand` for the gripper, together with `arm_type`, `arm_prefix`, `hand` and `ee_type`. A [`hardware_config`](ros2-control.md#hardware-configuration) writes gains differently: as joint-level parameters on each `<joint>`, named as in `control_gains.yaml` (`kp`, `kd`).
- With control enabled, `init_pos` supplies the initial position state of each bound joint. With either mock or real hardware selected, the URDF carries the same values. The display launch also reads the preset for the initial RViz slider positions. See [Initial positions](ros2-control.md#initial-positions).
- `hardware_config:=<file>` replaces this section entirely.

When you copy a preset, keep its `systems` as they are. Add a new part to `systems` only if this robot description should control it; see [CONTRIBUTING.md](../CONTRIBUTING.md#control).

## `preview`

Optional. Read only by `display_openarm.launch.py`, to set the initial RViz camera:

```yaml
preview:
  view:
    eye: {x: 1.62528513, y: -1.61810795, z: 0.78555713}
    lookat: {x: 0.0, y: 0.0, z: 0.0}
```

`eye` and `lookat` are in `robot.root_frame`, in metres. They must differ, and the view direction cannot be vertical.

## Previews

Rendered by [`dev/render_previews.py`](../dev/README.md#how-to-render-preview-images) in each preset's initial pose, seen from the direction of its `preview` view.

| Preview | Preset |
| --- | --- |
| <img src="images/presets/v1/default_bimanual.png" width="320" alt="v1/default_bimanual"> | `v1/default_bimanual` |
| <img src="images/presets/v1/default_single.png" width="320" alt="v1/default_single"> | `v1/default_single` |
| <img src="images/presets/v1/left_arm.png" width="320" alt="v1/left_arm"> | `v1/left_arm` |
| <img src="images/presets/v1/left_arm_with_parallel_link.png" width="320" alt="v1/left_arm_with_parallel_link"> | `v1/left_arm_with_parallel_link` |
| <img src="images/presets/v1/right_arm.png" width="320" alt="v1/right_arm"> | `v1/right_arm` |
| <img src="images/presets/v1/right_arm_with_parallel_link.png" width="320" alt="v1/right_arm_with_parallel_link"> | `v1/right_arm_with_parallel_link` |
| <img src="images/presets/v2/cell_bimanual.png" width="320" alt="v2/cell_bimanual"> | `v2/cell_bimanual` |
| <img src="images/presets/v2/default_bimanual.png" width="320" alt="v2/default_bimanual"> | `v2/default_bimanual` |
| <img src="images/presets/v2/left_arm.png" width="320" alt="v2/left_arm"> | `v2/left_arm` |
| <img src="images/presets/v2/left_arm_with_pinch_gripper.png" width="320" alt="v2/left_arm_with_pinch_gripper"> | `v2/left_arm_with_pinch_gripper` |
| <img src="images/presets/v2/right_arm.png" width="320" alt="v2/right_arm"> | `v2/right_arm` |
| <img src="images/presets/v2/right_arm_with_pinch_gripper.png" width="320" alt="v2/right_arm_with_pinch_gripper"> | `v2/right_arm_with_pinch_gripper` |

With `emit_grasp_frame:=true`, `v2/default_bimanual` also has a `grasp_frame` on each pinch gripper (red, green, blue: x, y, z):

<img src="images/presets/v2/default_bimanual_grasp_frame.png" width="480" alt="v2/default_bimanual with grasp frames">

### Examples

| Preview | Preset |
| --- | --- |
| <img src="images/presets/example/mobile_bimanual_example.png" width="320" alt="example/mobile_bimanual_example"> | `example/mobile_bimanual_example` |
