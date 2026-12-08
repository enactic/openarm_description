# Components

Each component of a preset is a directory `assets/<type>/<product>/`, found from the `type` and `product` fields. The component types are `arm`, `body`, `end_effector`, `sensor` and `accessory`. For example, `type: arm` and `product: openarm_v2.0` select `assets/arm/openarm_v2.0/`.

A new component directory needs no registration: presets find it by path, and `test/test_models.py` expands every directory under the five type directories. To create one, follow [Adding a component](adding-a-component.md).

The formats below follow the code in `assets/common/` (`components.xacro`, `validation.xacro`, `links.xacro`, `collisions.xacro`, `kinematic_chain.xacro`).

## Component types

| Type | Use for | Example |
| --- | --- | --- |
| `arm` | The manipulator arm | [`arm/openarm_v2.0`](../assets/arm/openarm_v2.0/) |
| `body` | The structure carrying the arms: a pedestal, lift, mobile base or Cell | [`body/example_mobile_platform`](../assets/body/example_mobile_platform/) |
| `end_effector` | A gripper, hand or other tool on the wrist | [`end_effector/pinch_gripper`](../assets/end_effector/pinch_gripper/) |
| `sensor` | The sensing device itself, including wrist cameras | [`sensor/b0495`](../assets/sensor/b0495/) |
| `accessory` | A rigid adapter or mount, such as a camera bracket. Must have exactly one link and no joints. | [`accessory/zed_mount`](../assets/accessory/zed_mount/) |

The type also changes one default: an instance attached to a `body` without a reference point is mounted on the body's first link; for other types, on the last link (see [`connection`](presets.md#connection)).

`assets/robot/` and `assets/common/` are not component types: `robot/` holds the [compatibility](migration.md) entry points and `common/` the shared Xacro.

## Shipped components

| Component | Links | Moving joints | Reference points |
| --- | --- | --- | --- |
| `arm/openarm_v1.0` | 8 | 7 | `ee_mount_point` |
| `arm/openarm_v2.0` | 8 | 7 | `ee_mount_point` |
| `body/cell` | 2 | 1 | `left_arm_mount_point`, `right_arm_mount_point`, `lifter_camera_mount_point`, `arm_origin`, `ceiling_camera_mount_point` |
| `body/example_mobile_platform` | 10 | 9 | `arm_origin`, `left_arm_mount_point`, `right_arm_mount_point`, `column_top_mount_point` |
| `body/v1.0` | 1 | 0 | `left_arm_mount_point`, `right_arm_mount_point` |
| `body/v2.0` | 1 | 0 | `left_arm_mount_point`, `right_arm_mount_point`, `arm_origin`, `camera_mount_point` |
| `end_effector/parallel_link` | 4 | 2 | `hand_tcp` |
| `end_effector/pinch_gripper` | 3 | 2 | `grasp_frame`, `camera_mount_point` |
| `sensor/b0495` | 1 | 0 | `camera_center`, `camera_optical_frame` |
| `sensor/zed` | from `zed_description` | | |
| `accessory/zed_mount` | 1 | 0 | `camera_mount_point` |

`pinch_gripper` and `zed` also have their own Xacro; see [Components with their own Xacro](component-xacro.md).

## Directory layout

```
assets/<type>/<product>/
├── README.md                 # optional: description, shown by GitHub and the preview site
├── config/
│   ├── struct/
│   │   ├── topology.yaml         # required
│   │   └── reference_points.yaml # required
│   ├── link/
│   │   ├── visuals.yaml          # required
│   │   ├── collisions.yaml       # required
│   │   └── collision_sets.yaml   # required for named sets
│   ├── inertials/
│   │   └── nominal.yaml          # required; other profiles optional
│   ├── joint/                    # required if topology.yaml has joints
│   │   ├── joint_origins.yaml
│   │   ├── joint_axes.yaml
│   │   ├── joint_limits.yaml
│   │   └── joint_dynamics.yaml   # optional
│   ├── control/                  # optional
│   │   ├── control_gains.yaml
│   │   └── initial_positions.yaml
│   └── preview.yaml              # optional
├── meshes/
│   ├── visual/
│   └── collision/
└── urdf/component.xacro      # optional: see component-xacro.md
```

Required here means required by the default YAML generator. A component with its own Xacro decides which files it reads; `sensor/zed` has only `config/preview.yaml`.

`inertials/nominal.yaml` is required because the single-component preview (`component:=`) always uses the `nominal` profile; presets may select another profile with `inertials`.

## Component config

The preset's `config` field is a mapping of component-specific parameters, or `null` when none are needed. It does not select a directory. The loader passes it to the component, which interprets and validates its own fields; for example, ZED reads `config.camera_model` and `config.camera_name`.

By default a component needs no Xacro. Its links, joints, meshes and inertials are generated from the YAML files in its `config/` directory, and it is attached to its parent with a fixed mounting joint. A component that cannot be described this way keeps its own Xacro; see [Components with their own Xacro](component-xacro.md).

## Poses and units

Every `origin` in these files is a mapping with all six keys: `x`, `y`, `z` in meters and `roll`, `pitch`, `yaw` in radians. (The preset's `connection.origin` is the only place where missing keys default to 0.) Masses are in kg and inertias in kg·m².

Other files refer to links and joints by their **keys** in `topology.yaml` (`base_link`, `link1`, `joint2`, …), never by their exported names.

## `struct/topology.yaml`

```yaml
# assets/end_effector/parallel_link/config/struct/topology.yaml (abridged)
links:
  base_link:
    name: link7
  link1:
    name: hand
  link2:
    name: right_finger
  link3:
    name: left_finger
joints:
  joint1:
    name: hand_joint
    type: fixed
    parent: base_link
    child: link1
  joint3:
    name: finger_joint2
    type: prismatic
    parent: link1
    child: link3
    mimic: {target: joint2, multiplier: 1, offset: 0}
```

| Field | Description |
| --- | --- |
| `links` | Mapping of link keys. The **first** link is the root, mounted on the parent component. Must not be empty. |
| `links.<key>.name` | Optional exported name; defaults to the key. The URDF name is the preset `prefix` + this name. |
| `joints` | Mapping of joint keys; `{}` for a rigid component. |
| `joints.<key>.name` | Optional exported name; defaults to the key. |
| `joints.<key>.type` | `fixed`, `revolute`, `continuous` or `prismatic`. |
| `joints.<key>.parent`, `child` | Link keys. |
| `joints.<key>.mimic` | Optional: `target` (a joint key), `multiplier`, `offset`. |
| `collapse_empty_end` | Optional, default `false`. If `true` and the last link has no visual, collision or inertial, a child component mounted on a reference point of that link takes its place, so the empty link is not emitted. At most one eligible child can take its place: its descriptor must support a frame shift and its mount must use a reference point on the empty terminal link. A second eligible child fails with `multiple children competing to collapse the same terminal empty link`. The declared link name stays reserved even after folding. |

Checks: exported link names and joint names must be unique within the component; every non-root link has exactly one parent joint; the root has none.

## `struct/reference_points.yaml`

Named frames on the component. Child components attach to them with `connection.parent_reference_point`.

```yaml
# assets/sensor/b0495/config/struct/reference_points.yaml (abridged)
camera_optical_frame:
  parent: base_link
  emit: true
  origin: {x: 0.0, y: 0.0, z: 0.033650006075352935, roll: 0.0, pitch: 0.0, yaw: 1.5707963267948966}
```

| Field | Description |
| --- | --- |
| `<key>` | The name used by `parent_reference_point`. |
| `parent` | Link key the frame is attached to. |
| `origin` | Pose relative to that link. |
| `outward_axis` | Optional. Identifies the outward normal of the parent's mating face in the reference point's local frame (`+x`, `-x`, `+y`, `-y`, `+z` or `-z`). Include it when known so readers and tools can interpret the mounting direction. Omitting it has no effect on the generated URDF. |
| `emit` | Optional, default `false`. If `true`, the frame is also written to the URDF as a link named `prefix` + key, with a fixed joint `<link>_joint`. A child can attach to a reference point whether or not it is emitted. |

Other keys are ignored, so a file can keep notes such as the `meta` entries in `end_effector/pinch_gripper`. Use `{}` for a component that offers no frames.

`emit_grasp_frame:=true` emits the reference point named `grasp_frame` even if `emit` is `false`. Only `end_effector/pinch_gripper` handles this, in its own Xacro.

For a camera, keep separate frames for the mechanical mount, the sensor center and the optical frame (x right, y down, z forward), as `sensor/b0495` does.

### Mounting frames

For a new mount, place both frames on their mating faces so that `connection.origin` only needs to orient the child. The V1 wrist keeps the original joint frame; its flange is 20.5 mm away along the outward normal.

Record the normal in the unmirrored component. When a preset reflects that reference point, apply the same reflection to the direction vector before using it. For example, the V1 wrist's `+y` becomes `-y` on the mirrored left wrist.

Examples of mounting transforms in the shipped presets:

| Mount | `connection.origin` |
| --- | --- |
| An arm on a V1 or V2 pedestal, a camera on a gripper's `camera_mount_point` | none |
| `pinch_gripper` and `parallel_link` on an arm's `ee_mount_point`, an arm on a Cell arm mount | rotation only (`pitch`) |
| `zed` on `zed_mount` | a few millimeters of translation, because the ZED origin is set by `zed_description` |

## `link/visuals.yaml`

```yaml
# assets/accessory/zed_mount/config/link/visuals.yaml
default:
  base_link:
    origin: {x: 0, y: 0, z: 0, roll: 0, pitch: 0, yaw: 0}
    geometry:
      mesh: package://openarm_description/assets/accessory/zed_mount/meshes/visual/zed_mount.dae
      scale: {x: 1, y: 1, z: 1}
```

The top-level keys are geometry groups. `default` is required; presets select another group with `visuals`. Each group maps link keys to **one** visual: `origin` relative to the link, and `geometry` with `mesh` (a `package://` URI) and `scale` (the factor from mesh units to meters). Links without an entry have no visual. Mesh materials are kept as embedded in the file.

## `link/collisions.yaml`

Each group selects a collision set for each link it includes. Set names are local to the link. For example, the V2 arm uses `link2: single` in its `default` group and `link2: symp_convex_3parts` in `split_isaac`. A component without collision geometry can use `default: {}` (`sensor/b0495`). See the [V2 collision groups](../assets/arm/openarm_v2.0/config/link/collisions.yaml).

## `link/collision_sets.yaml`

The top-level keys are link keys. Each named set contains one collision entry or an ordered list of entries. Each entry specifies its `origin` relative to the link, and either `geometry.mesh` with `geometry.scale`, or `geometry.box` with its full x/y/z dimensions in meters. The optional `name` identifies a part in a multi-entry set. For example, the ZED mount's `base_link.normal_mesh_2parts` set contains its support and shell. See the [ZED mount collision sets](../assets/accessory/zed_mount/config/link/collision_sets.yaml).

## `inertials/<profile>.yaml`

```yaml
# assets/accessory/zed_mount/config/inertials/nominal.yaml
base_link:
  origin: {x: 0.014296, y: 0.0034952, z: 0.047826, roll: 0, pitch: 0, yaw: 0}
  mass: 0.13704
  inertia: {xx: 0.00018293, xy: -6.3997e-06, xz: -3.1024e-05, yy: 0.00011247, yz: -8.6526e-06, zz: 0.00012779}
```

One entry per link key: `origin` is the center of mass and the frame of the inertia tensor, `mass` in kg, `inertia` the six tensor terms in kg·m². A link without an entry is written without `<inertial>`. `{}` is allowed (`sensor/b0495`). See [CONTRIBUTING.md](../CONTRIBUTING.md#missing-data) for what to do without measured values.

## Joint files

Read only when `topology.yaml` has joints. Each file maps joint keys to one entry.

| File | Entry | Needed for |
| --- | --- | --- |
| `joint/joint_origins.yaml` | `origin`: child link frame relative to the parent link frame | every joint |
| `joint/joint_axes.yaml` | `axis: {x, y, z}`, a unit vector | every non-fixed joint |
| `joint/joint_limits.yaml` | `limit: {lower, upper, velocity, effort}`; `lower`/`upper` in rad or m | every revolute or prismatic joint |
| `joint/joint_dynamics.yaml` | named groups of `damping`, `frictionloss`, `armature` per joint, optionally with `if_sim: true` | optional |

```yaml
# assets/end_effector/parallel_link/config/joint/joint_limits.yaml
joint2:
  limit: {lower: 0.0, upper: 0.044, velocity: 0.661, effort: 150.75}
```

A joint missing from a file it needs fails with a message that names the joint and the file, for example ``Revolute joint `openarm_right_joint1` (key `joint1`) is missing from joint/joint_limits.yaml``. Entries supplied by a preset's `origin_override_joints` or `limit_override_joints` count.

`joint_dynamics.yaml` is selected with the preset's `joint_dynamics` field and passed to tools that read the component descriptions; it is not written to the URDF. `parallel_link` has `mujoco` and `isaac` groups.

## `control/control_gains.yaml` and `control/initial_positions.yaml`

Optional. Named groups keyed by joint key, selected by `control_gains` and `init_pos` in a preset's [`systems`](presets.md#systems) or a [`hardware_config`](ros2-control.md#hardware-configuration):

```yaml
# assets/arm/openarm_v2.0/config/control/initial_positions.yaml
default: {}
folded:
  joint4: 1.5707963267948966
```

Here `joint4` starts at π/2 rad when the system selects `folded`. Other bound joints default to zero. Position values use radians for rotational joints and meters for prismatic joints. See [Initial positions](ros2-control.md#initial-positions).

A group may set `if_sim: true`; units and the `unit` mapping are described in [ros2_control](ros2-control.md).

## `config/preview.yaml`

Optional standalone preview settings:

- `view`: `eye` and `lookat` in meters for the initial standalone RViz camera. The renderer uses the same viewing direction for the component overview and in each link's local axes for the link gallery. The opposite collision view rotates 180° about the link's Z axis.
- `config`: the component `config` to use when `config:=` is not given. `sensor/zed` needs one.

Presets never read it.

## Preview images

The [preview site](../README.md#robot-presets) has a page for each component with a `README.md`: the README, the overview image, the numbered reference frames and, for each link, its appearance and collision sets. Everything after the README is generated, so do not add images or reference-frame lists to the README. GitHub Actions renders the images for each pull request and publishes them after merge. To preview a change locally, run [`dev/render_previews.py`](../dev/README.md#how-to-render-preview-images) with the component's `type/product`.
