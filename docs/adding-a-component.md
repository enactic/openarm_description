# Adding a component

This tutorial adds a new part to OpenArm and mounts it in a preset. It works through three cases, from simplest to most involved:

1. [A rigid part](#1-a-rigid-part): a bracket, adapter or other single solid piece. Uses `assets/accessory/zed_mount/` as the template.
2. [A part with joints](#2-a-part-with-joints): a gripper or other articulated device. Uses `assets/end_effector/parallel_link/` as the template.
3. [A vendor model](#3-a-vendor-model): a device whose maker publishes its own ROS description. Uses `assets/sensor/zed/` as the template.

At the end there is a table of [common errors](#common-errors). When you are ready to open a pull request, use the checklist in [CONTRIBUTING.md](../CONTRIBUTING.md).

## Before you start

You need this package in a ROS 2 workspace, built with `--symlink-install` and sourced (see [Installation](../README.md#installation)):

```bash
cd ~/ros2_ws
colcon build --packages-select openarm_description --symlink-install
source install/setup.bash
share="$(ros2 pkg prefix --share openarm_description)"
```

> [!IMPORTANT]
> `--symlink-install` links the files that existed at build time. Edits to those files take effect immediately, but **a new file or directory (a component, a mesh, a preset) is not visible until you build again**. Until then, xacro reports `[Errno 2] No such file or directory` for it.

Decide two things first:

- **Is the product already in the repository?** If you only want to mount an existing product in another place, you do not need a new component. Add an entry to a preset (step 5 below). For example, `presets/v2/default_bimanual.yaml` mounts the same `sensor/b0495` camera twice, once on each gripper.
- **Which type is it?** The type is the directory under `assets/` and the `type` field in a preset. See [Components](components.md#component-types). A bracket that carries a camera is an `accessory`; the camera itself is a `sensor`.

## 1. A rigid part

In this example we add a bracket called `my_bracket`, mount it on the right gripper's `camera_mount_point`, and move the B0495 camera onto the bracket.

### Step 1: Copy the template

```bash
cd ~/ros2_ws/src/openarm_description
cp -r assets/accessory/zed_mount assets/accessory/my_bracket
```

Update the copied `my_bracket/README.md` with your bracket's name and mounting points. For a temporary component or placeholder, you can remove the copied README to omit its [gallery page](components.md#preview-images).

```
assets/accessory/my_bracket/
├── README.md                       # optional component description
├── config/
│   ├── struct/topology.yaml          # the links (one, for a rigid part)
│   ├── struct/reference_points.yaml  # named poses relative to the component's links
│   ├── link/visuals.yaml             # visual meshes per link
│   ├── link/collisions.yaml          # selects a collision set for each link
│   ├── link/collision_sets.yaml      # geometry and poses for each set
│   └── inertials/nominal.yaml        # mass, center of mass and inertia per link
└── meshes/
    ├── visual/
    └── collision/
```

The component needs no registration: the directory name is the `product`, and the tests find it automatically.

### Step 2: Replace the meshes

Put your meshes in `meshes/visual/` and `meshes/collision/` and remove the copied ZED mount files. Then point `config/link/visuals.yaml` and `config/link/collision_sets.yaml` at the new meshes. For the visual:

```yaml
# config/link/visuals.yaml
default:
  base_link:
    origin: {x: 0, y: 0, z: 0, roll: 0, pitch: 0, yaw: 0}
    geometry:
      mesh: package://openarm_description/assets/accessory/my_bracket/meshes/visual/my_bracket.dae
      scale: {x: 1, y: 1, z: 1}
```

- `default` is the geometry group used unless a preset selects another one. It is required.
- `origin` is the mesh pose relative to the link frame, in meters and radians.
- `scale` converts mesh units to meters. The ZED mount meshes are already in meters (`1`); the parallel-link gripper meshes are in millimeters (`0.001`). Apply the conversion once, either here or in the mesh file, not both.

For a single collision mesh, replace the copied set with your own entry:

```yaml
# config/link/collision_sets.yaml
base_link:
  single:
    origin: {x: 0, y: 0, z: 0, roll: 0, pitch: 0, yaw: 0}
    geometry:
      mesh: package://openarm_description/assets/accessory/my_bracket/meshes/collision/my_bracket.stl
      scale: {x: 1, y: 1, z: 1}
```

Select that set in `config/link/collisions.yaml`:

```yaml
default:
  base_link: single
```

See the [collision set format](components.md#linkcollision_setsyaml) for mesh and box entries.

Check each new mesh with the mesh checker, passing the scale from the YAML:

```bash
uv run dev/check_mesh.py visual \
  assets/accessory/my_bracket/meshes/visual/my_bracket.dae --scale 1 1 1
```

It prints the assembled size in meters; compare it with a known dimension of the part. Use `collision` instead of `visual` for collision meshes. DAE files must declare `<up_axis>Z_UP</up_axis>`.

### Step 3: Set the frames, inertia and attachment points

- **`config/struct/topology.yaml`**: a rigid part has one link and no joints. Keep it as copied:

  ```yaml
  links:
    base_link: {}
  joints: {}
  ```

  The link frame `base_link` is the mounting datum: the point and orientation that meet the parent part. Place your meshes so that this frame sits on the mounting surface.

- **`config/inertials/nominal.yaml`**: mass in kg, center of mass (`origin`) relative to the link frame, and the inertia tensor in kg·m² about the center of mass. Use values from CAD or measurement. Do not guess them; see [CONTRIBUTING.md](../CONTRIBUTING.md#missing-data) for what to do when you have none.

- **`config/struct/reference_points.yaml`** defines named poses relative to the component's links. This bracket uses `camera_mount_point` to mount the camera. Set its `origin` to the camera's mounting pose on your bracket:

  ```yaml
  camera_mount_point:
    parent: base_link
    outward_axis: +z    # use this if local +Z points out of the face the camera sits on
    emit: true          # also write this frame into the URDF as a link
    origin: {x: 0.026, y: 0.009, z: 0.066, roll: 0, pitch: 1.082, yaw: 0}
  ```

  Check the sign of `outward_axis` against the mating surface when adapting the copied mount.

  A camera can define an optical frame and a gripper can define a tool center point (TCP) even when nothing attaches there. For a component with no additional reference points, the complete `config/struct/reference_points.yaml` is:

  ```yaml
  {}
  ```

### Step 4: Build and preview the part alone

Build again, because `my_bracket/` is a new directory, then preview it:

```bash
cd ~/ros2_ws
colcon build --packages-select openarm_description --symlink-install
source install/setup.bash
ros2 launch openarm_description display_openarm.launch.py component:=accessory/my_bracket
```

Or generate the URDF and check its structure:

```bash
xacro "$share/urdf/component.urdf.xacro" component:=accessory/my_bracket > /tmp/my_bracket.urdf
check_urdf /tmp/my_bracket.urdf
```

This bracket uses the default YAML generator, whose standalone preview reads `config/inertials/nominal.yaml`; keep that file even if its contents are `{}`.

To contribute the component, also add a row for it to the [Shipped components](components.md#shipped-components) table, keeping the type order used there, with its number of links and moving joints and its reference points.

### Step 5: Mount it in a preset

Copy the preset closest to the robot you want into a new file. Here we start from `v2/right_arm_with_pinch_gripper` and put the result in `presets/example/` (see [CONTRIBUTING.md](../CONTRIBUTING.md#choose-the-preset-directory) for when to use `example/` or an arm family directory):

```bash
cd ~/ros2_ws/src/openarm_description
cp presets/v2/right_arm_with_pinch_gripper.yaml presets/example/my_bracket_demo.yaml
```

Make three changes:

```diff
 robot:
   name: openarm_v20
   root_frame: world
   components:
     - primary_arm
     - primary_arm_end_effector
+    - primary_arm_end_effector_bracket
     - primary_arm_end_effector_camera
 ...
+primary_arm_end_effector_bracket:
+  type: accessory
+  enabled: true
+  product: my_bracket
+  config: null
+  inertials: nominal
+  prefix: openarm_right_bracket_
+  connection:
+    attach_to: primary_arm_end_effector
+    parent_reference_point: camera_mount_point
 primary_arm_end_effector_camera:
   type: sensor
   ...
   connection:
-    attach_to: primary_arm_end_effector
+    attach_to: primary_arm_end_effector_bracket
     parent_reference_point: camera_mount_point
```

1. **Add the instance name to `robot.components`.** An entry that is not in this list is not built, and nothing warns you unless another part attaches to it.
2. **Add the instance entry.**
   - `type` and `product` select `assets/accessory/my_bracket/`.
   - `inertials` selects `config/inertials/nominal.yaml`.
   - `prefix` is prepended to every link and joint name of this instance. It must make them unique in the robot: with `prefix: openarm_right_`, the bracket's `base_link` would collide with the arm's `openarm_right_base_link`.
   - `connection.attach_to` is the parent **instance** name in this preset; `parent_reference_point` is a reference point **key** in the parent product's `reference_points.yaml` (here, the pinch gripper's `camera_mount_point`). An optional `connection.origin` adds an offset from that point, as the ZED camera in `v2/default_bimanual` does.
3. **Free the mount point.** Nothing stops two parts from using the same reference point. Here the camera moves from the gripper to the bracket.

To contribute this preset, add `example/my_bracket_demo` to the [Examples table in the root README](../README.md#examples).

```markdown
| [`example/my_bracket_demo`](presets/example/my_bracket_demo.yaml) | V2 right arm with a wrist camera on a custom bracket |
```

The tests check that the README's Robot presets section links to every preset YAML file.

The full list of preset fields is in [Robot presets](presets.md#instance-entries).

### Step 6: Build and preview the assembly

The preset is a new file, so build again:

```bash
cd ~/ros2_ws
colcon build --packages-select openarm_description --symlink-install
source install/setup.bash
ros2 launch openarm_description display_openarm.launch.py robot_preset:=example/my_bracket_demo
```

Check the result:

```bash
xacro "$share/urdf/openarm.urdf.xacro" robot_preset:=example/my_bracket_demo > /tmp/demo.urdf
check_urdf /tmp/demo.urdf
```

`check_urdf` prints the link tree. The bracket should appear between the gripper and the camera:

```
child(1):  openarm_right_ee_base_link
    child(1):  openarm_right_bracket_base_link
        child(1):  openarm_right_bracket_camera_mount_point
            child(1):  openarm_right_camera_base_link
                child(1):  openarm_right_camera_optical_frame
```

In RViz, check that the mounting surfaces meet, that the visual and collision geometry line up, and that the camera points the right way.

To contribute, render the previews with [`dev/render_previews.py`](../dev/README.md#how-to-render-preview-images): `accessory/my_bracket` and `accessory/my_bracket/links` for the component, `example/my_bracket_demo` for the preset. If the preset is meant for users, add it to the [Robot presets](../README.md#robot-presets) table in `README.md`. The [preview site](presets.md#previews) shows the preset with its image either way. To show the images in your pull request, [publish previews from your fork](../dev/README.md#how-to-publish-previews-from-your-fork).

### Step 7: Run the tests

From a sourced ROS environment, at the repository root:

```bash
bash test/run.sh "$(mktemp -d)"
```

The tests automatically discover and expand every preset matching `presets/*/*.yaml`, including presets in new groups. They also expand every component under the five type directories. For each model, they check that referenced meshes exist and that link and joint names are unique.

## 2. A part with joints

A part with joints uses the same steps, with more files. Copy `assets/end_effector/parallel_link/` as the template:

```bash
cp -r assets/end_effector/parallel_link assets/end_effector/my_gripper
```

Update the mesh paths in `config/link/*.yaml` as in step 2, then fill in the following.

### Links and joints

`config/struct/topology.yaml` lists the links and the joints between them. The first link is the root, mounted on the parent part:

```yaml
links:
  base_link:
    name: link7          # optional exported name; the key stays the same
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
  joint2:
    name: finger_joint1
    type: prismatic
    parent: link1
    child: link2
  joint3:
    name: finger_joint2
    type: prismatic
    parent: link1
    child: link3
    mimic:
      target: joint2     # a joint key in this file, not its exported name
      multiplier: 1
      offset: 0
```

Every other file refers to links and joints by their **keys** (`base_link`, `link1`, `joint2`, …). `name` only changes the name written to the URDF, after the preset `prefix`. With the `openarm_` prefix in `v1/default_single`, `joint2` becomes `openarm_finger_joint1`.

### Joint files

A component with joints also needs `config/joint/joint_origins.yaml`, `joint_axes.yaml` and `joint_limits.yaml`, keyed by joint key; `joint_dynamics.yaml` is optional. The formats are in [Components](components.md#joint-files). Use these same link keys for visuals, collision set selections and inertials.

For revolute and prismatic joints, provide limits in the component file or a preset override. If both are missing, expansion reports the joint name and the missing entry. A link without an inertial entry is written without `<inertial>`, which is fine for a massless frame but not for a moving link.

### Mounting and control

Mount the gripper in a preset as in step 5. Here we copy `v1/default_single` and change `product: parallel_link` to `product: my_gripper`.

That preset already binds the gripper's `joint2` in its `systems` section. If your part has different joint keys, update the binding, or remove the part from `systems` if it is not controlled through this robot description. A system that names an unknown joint fails with a message identifying the system, instance and joint key. See [ros2_control](ros2-control.md) for the `systems` format.

`config/control/control_gains.yaml` and `config/control/initial_positions.yaml` are optional; they hold the groups that `systems` can select with `control_gains` and `init_pos`.

### Checks for moving parts

Besides the checks from part 1, move each joint in the RViz joint state GUI and check the direction, the limits at both ends, and that mimic joints follow.

## 3. A vendor model

When the device maker publishes a ROS description package, use it instead of copying its meshes. `assets/sensor/zed/` is the example:

- `package.xml` declares `<depend>zed_description</depend>`, and CI checks out a pinned commit of that package (see `.github/workflows/test.yaml`).
- The component has no `config/` model files. Instead, `urdf/component.xacro` defines `describe_component` and `emit_component`, and `urdf_wrapper/openarm_zed_wrapper.xacro` includes the vendor Xacro.
- Options such as the camera model are passed through the preset's `config` mapping, for example `config: {camera_name: openarm_body_zed, camera_model: zedm}`.
- `config/preview.yaml` gives the single-component preview a default `config`; without one, the ZED fails with ``requires config.camera_model``.

The interface is described in [Components with their own Xacro](component-xacro.md). If the vendor package cannot be used as a dependency, you may copy its files into the component directory, subject to the license and import-script rules in [CONTRIBUTING.md](../CONTRIBUTING.md#source-and-license).

## Common errors

All of these were reproduced against the current code.

| What you see | Cause | Fix |
| --- | --- | --- |
| `[Errno 2] No such file or directory: '.../assets/<type>/<product>/config/struct/topology.yaml'` | Wrong `type` or `product`, or the component directory is new and the workspace was not rebuilt. | Check the spelling against `assets/<type>/`; rebuild. |
| `[Errno 2] No such file or directory: '.../presets/<group>/<name>.yaml'` | Wrong `robot_preset`, or a new preset file and no rebuild. | Check the name; rebuild. |
| `[Errno 2] No such file or directory: '.../inertials/<profile>.yaml'` | The preset's `inertials` names a profile the product does not have. | Use a file name from `config/inertials/`. |
| `[Errno 2] ... joint/joint_limits.yaml` (or `joint_origins`, `joint_axes`) | The topology has joints but the joint file is missing. | Add the file; see [Joint files](components.md#joint-files). |
| ``component `A` attaches to missing parent `B` `` | `attach_to` does not name an instance in this preset. | Use the instance key, not the product name. |
| ``references missing parent_reference_point `P` on `B` `` | `P` is not a key in the parent product's `reference_points.yaml`. | Check the parent's reference points. |
| ``attaches to `B`, but `B` is not listed in robot.components`` | `B` has an entry but is not in the list. | Add `B` to `robot.components`. |
| ``attaches to disabled parent `B` `` | `B` has `enabled: false`. | Enable `B` or attach elsewhere. |
| ``robot.components references missing component `B` `` | `B` is in the list but has no entry. | Add the entry or remove the name. |
| ``unknown visuals group `G` `` (or `collisions`) | The preset selects a geometry group the product does not define. | Use a group from the corresponding `visuals.yaml` or `collisions.yaml`, or omit the field to use `default`. |
| ``unknown collision set in group `G` (link, set)`` | A selection in `collisions.yaml` has no matching set for that link. | Check the link key and set name in `collision_sets.yaml`. |
| ``Component `...` must define one rigid link and no internal joints`` | A component of type `accessory` has joints. | Use another type, such as `end_effector`. |
| ``has a joint referencing an unknown link`` | A joint's `parent` or `child` is not a link key. | Fix `topology.yaml`. |
| ``Joint `...` (key `jointN`) is missing from joint/joint_origins.yaml`` (or `joint_axes.yaml`, `joint_limits.yaml`) | A joint has no entry in that file. Revolute and prismatic joints need limits; fixed joints need no axis. | Add the entry. |
| ``joint `jointN` mimics unknown joint `jointM` `` | A `mimic.target` is not a joint key. | Use the driving joint's key, not its exported name. |
| ``System `S` references unknown joint `jointN` of component `C` `` | `systems` binds a joint the component does not have. | Use a joint key from the component's `topology.yaml`. |
| ``component `C` must define enabled`` (or `type`, `inertials`) | A required field is missing from the instance entry. | Add it; see [Robot presets](presets.md#instance-entries). |
| ``link name `N` is produced by `A` and `B` `` (or `joint name`) | Two instances produce the same name, usually two instances of the same product with the same `prefix`. | Change the `prefix` of one of them. Instances of different products can share a prefix, as the arm, gripper and camera on each side of `v2/default_bimanual` do. |
| No error, but the part is missing | The entry is not in `robot.components` and nothing attaches to it. | Add it to `robot.components`. |
| No error, but two parts overlap | Two parts use the same `parent_reference_point`. | Move one of them. |
| An edit has no effect | You changed a file in `build/` or `install/`, or you built without `--symlink-install`. | Edit the source tree; rebuild. |
