---
name: openarm-add-component
description: Add or mount a device in openarm_description from a vendor model, CAD export, or existing component. Use for component YAML, vendor Xacro adapters, assembly presets, and checking the mounted geometry and frames.
---

<!--
Copyright 2026 Enactic, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Add an OpenArm component

## Choose the change

Start with the requested assembly preset and its parent component. Identify the product, which physical mounting datum the user means, and whether the request covers standalone preview, an assembled model, or control. For a new product, the preset fields `type` and `product` select its directory `assets/<type>/<product>/`. Choose the type by the device's role in the assembly:

| Type | Use for | Existing product |
| --- | --- | --- |
| `arm` | The manipulator arm | `assets/arm/openarm_v2.0/` |
| `body` | The structure carrying the arm, including a pedestal, lift, mobile base or Cell | `assets/body/example_mobile_platform/` |
| `end_effector` | A gripper, hand or other working tool on the wrist | `assets/end_effector/pinch_gripper/` |
| `sensor` | The sensing device itself, including wrist-mounted cameras | `assets/sensor/b0495/` |
| `accessory` | A rigid adapter or mount, such as the bracket carrying a camera | `assets/accessory/zed_mount/` |

Keep the product's YAML in `config/` and its local geometry in `meshes/visual/` and `meshes/collision/` as applicable. Put the instance, parent connection and mounting pose in `presets/<family>/<name>.yaml`. An existing product mounted in a second location normally needs only a new preset entry. The preset's `config` field passes device-specific options; it does not select the product directory.

See the two B0495 instances in `presets/v2/default_bimanual.yaml` for an example of reuse. For a new product with an upstream repository, use the first workable option below. Record why you needed a fallback in the handoff.

1. **Use the installed upstream description.** Declare the ROS package dependency in `package.xml` and decide how each supported ROS distribution obtains it: prefer a released binary package, and pin a source commit only when the package is unreleased or a specific revision is needed. `zed_description` is the current source-pinned example. Verify that the new preset expands in a clean CI environment. If a released preset uses the dependency, verify the release build too. Pass the model identifier, package-relative URDF or Xacro path, or other vendor options through the component's `config` mapping. Let its adapter resolve the installed resource and validate the options. In the component's `urdf/component.xacro`, override `describe_component`, `emit_component`, or both as needed. Use `assets/sensor/zed/urdf/component.xacro` and "Components with their own Xacro" in the root README as references. Check that the result mounts the vendor root once, resolves its mesh URIs, and has unique names when instantiated twice.
2. **Vendor the product description and its geometry.** If the upstream package cannot be consumed as a dependency, import the product URDF/Xacro and the mesh and material files it actually references into the component directory. Preserve joint frames, mimic relations and inertials. Adapt paths and names at the component boundary. A complete vendor `<robot>` document needs an adapter or an import-time conversion before its links and joints can be emitted into the assembled robot.
3. **Rebuild the component config locally.** Use the default YAML generator when there is no usable upstream description (for example CAD-only input), or when adapting the vendor model would be more involved than describing the device locally. See `assets/accessory/zed_mount/` for a rigid link and `assets/end_effector/parallel_link/` for an articulated device. A default `accessory` has one link and zero internal joints.

Whenever copying or deriving upstream meshes, product URDFs or source-specific config (including inertials), keep a **manual import script in the component directory**. Record the upstream repository URL and exact commit SHA with the script. Include the input file selection and any path, unit, frame or name conversions needed to reproduce the checked-in files. Verify a rerun from the pinned checkout. For every external source, including CAD, measurements and parameter tables, check the license covering the specific files and record it with the source. Verify that the intended use and any redistribution are compatible with this Apache-2.0 repository. Preserve required attribution, license text and notices. If permission is unclear, ask for a suitably licensed source before importing or deriving assets or values. An installed dependency consumed directly needs no copy step.

## Describe the device

- Use the mounting datum to place the root frame. Express visual and collision origins relative to their owning link in metres. Inspect the mesh coordinates, file unit metadata (STL has none), scene transforms and URDF scale together. A raw 40-unit span representing 40 mm needs a factor of 0.001 **once**; an imported span already measuring 0.040 m uses scale 1. Compare a known dimension on each assembled visual and collision. Use Z-up geometry, verify its orientation against a recognizable feature, and explicitly declare `<up_axis>Z_UP</up_axis>` in the DAE asset metadata. Use the mesh check below on the assets actually referenced by the new component.
- Decide handedness from the physical parts. For the same camera or gripper mounted twice, first try two rigid mounting transforms. Use the correct variant for physically distinct left/right parts. If a true reflection is needed, put it in the instance's `reflect` configuration, scope its `include` lists to the intended local links, joints and reference points, and account for any mirroring already baked into the asset. Verify an asymmetric feature, positive joint motion and frame orientation on each side.
- For the default generator, follow `assets/common/components.xacro` when selecting files. It reads `config/struct/{topology,reference_points}.yaml`, `config/link/{visuals,collisions}.yaml` and the selected `config/inertials/<profile>.yaml`. Supply a complete `default` geometry group. A visual-only sensor can use `default: {}` for collision and `{}` for nominal inertials, as B0495 does. These empty maps allow expansion; apply the preset placement rules below when supplying a new assembly.
- Keep stable local keys (`base_link`, `link1`, `joint1`, …) in topology and cross-references. Use optional `name` for the exported local name and the preset's instance `prefix` for disambiguation. For internal joints supply origins, axes and limits in `config/joint/`; a follower joint's `mimic.target` names the driving joint's local key in topology.
- Put attachment references on their owning links. Mark frames needed by downstream consumers with `emit: true`. For cameras, distinguish the mechanical mount, the physical sensor center and the optical frame (right/down/forward). Keep available intrinsics with the camera. For grippers, measure TCP position from the mounting datum **and** relative to the fingertips when changing finger geometry.
- Systems are optional. Leave the new device out of the preset’s `systems` when the request only covers modeling or mounting, even if the device has actuated joints. A passive device or a device controlled separately needs no preset system. When copying a preset, keep its existing `systems` entries as written, including any omitted `plugin`. When adding a system for a new actuated device, set `plugin: mock_components/GenericSystem` explicitly and bind its known active joints. Apply this rule in every preset directory. Prefer to define and implement the device's real hardware plugin in the downstream control repository, or depend on a vendor driver there. Supply its plugin identifier and driver-specific parameters (such as motor IDs and CAN settings) through that repository's `hardware_config`. The description passes these values into the URDF without hardcoding the plugin identifier or parameter names or depending on the driver package. The file's `systems` replace the preset's full system list.
- Selecting a simulation-only gain or initial pose requires `if_sim: true` on its system, independently of the plugin. Keep simulation-specific dynamics tagged in the component profile. Follow the README for joint gain units; specify `jointN.unit` only for an exception. If control or dynamics values lack a reliable source, leave the optional group empty or unselected. Look for appropriately licensed references or ask the user for data.

## Mount it

List the instance in `robot.components` after its parent. Set `type`, `product`, `enabled`, `inertials`, and `prefix` on its preset entry. Use `config: null` or a mapping of device-specific options. Connect it with `connection.attach_to` (the parent **instance**) and `parent_reference_point` (the parent's **local reference key**). Check for another device already occupying that mount.

Choose the preset directory by the purpose and completeness of the assembly:

- Use `presets/example/` for a requested example or an assembly with placeholder visuals.
- A single rigid `sensor` may omit inertials, collision geometry, or both in a regular preset.
- A single rigid `accessory` may omit inertials. It needs collision geometry for a regular preset. A box or another simple primitive fitted to the part is sufficient. Keep an assembly with a collisionless accessory under `presets/example/` until collision geometry is provided.
- For other physical components, use `example/` while required inertia or collision data is missing. For body, base, arm and articulated end-effector links, check positive mass, COM and tensor frame, positive principal moments, and the inertia triangle inequalities. Pure reference frames carry no physical mass.
- Estimate missing inertials from licensed sources only when the user requests or approves it. Record the source revision, license, material or mass assumptions, and reference frame. Identify estimates separately from measurements.
- A box or another verified primitive can adequately represent a link. If an articulated component uses primitives throughout and most moving links each have just one primitive, check the fit against the physical shapes and consider `example/`. If the intended collision fidelity is unclear, ask the user before classifying the preset.
- For a regular assembly, prefer the existing arm family (`presets/v1/` or `presets/v2/`). A different gripper, sensor or base can stay in that family, as in `presets/v2/cell_bimanual.yaml`. Create `presets/<family>/` when the assembly will be maintained as a distinct product family or fits none of the existing families. Include a new family in preset test discovery. Pass `<family>/<name>` to the public entry.

For example, trace `secondary_arm_end_effector_camera` in `presets/v2/default_bimanual.yaml`: the parent gripper supplies `camera_mount_point`; the B0495 supplies its base link and optical frame.

## Check new meshes

Run [scripts/check_mesh.py](scripts/check_mesh.py) on each new or modified referenced DAE or STL. Pass the actual scale from the expanded URDF and, when known, the expected longest dimension in metres. For DAE, the checker applies node transforms and declared units. It measures in the RViz convention and fails the check for a missing or non-`Z_UP` declaration. Compare the result with a known CAD dimension. Mirroring is intentional for some instances.

```bash
uv run .agents/skills/openarm-add-component/scripts/check_mesh.py visual "$mesh" --scale 0.001 0.001 0.001
```

The script declares NumPy, SciPy, trimesh and pycollada as inline dependencies, so `uv run` provides them in a temporary environment. `convex` also needs Open3D: use `uv run --with open3d`. Without uv, run it with `python3` from an environment that has these packages. They are development tools; keep them out of `package.xml`. Visual checks flag normals and winding. Use `collision` to also flag open and non-manifold edges and small isolated face groups. Ordinary CAD assets may contain contacting pieces or duplicate faces; inspect warnings in context before repairing them. Use `convex` only for an STL explicitly supplied as one convex hull. This also checks connectedness, manifold vertices, self-intersections, duplicate/degenerate faces, outward orientation, and hull volume. Check each declared hull separately. Warnings on ordinary meshes are advisory; a failed convex check needs resolution before describing that asset as a convex hull. For other formats inspect the equivalent properties in the source tool.

## Verify the result

Build and source the overlay containing the change. Set `component` and `preset` to the new identifiers (for example `sensor/b0495` and `v2/default_bimanual`). Expand each entry separately:

```bash
out="$(mktemp -d)"
share="$(ros2 pkg prefix --share openarm_description)"
xacro "$share/urdf/component.urdf.xacro" component:="$component" > "$out/device.urdf"
xacro "$share/urdf/openarm.urdf.xacro" robot_preset:="$preset" > "$out/assembly.urdf"
```

For an adapter that requires options, also pass its `config` mapping to the standalone Xacro. The RViz launch can obtain standalone defaults from `config/preview.yaml`. To inspect either expansion, run `ros2 launch openarm_description display_openarm.launch.py` with **one** selector, `component:="$component"` or `robot_preset:="$preset"`.

Check the generated parent/child names, mesh URIs, and installed pose against the source datum. Inspect the mounting surfaces and visual/collision alignment. For a moving device, check the sign, limits and mimic motion at the endpoints and an intermediate position. For a sensor, check the optical axis in the assembled frame. An emitted frame alone does not verify its physical calibration.

Compare the copied `systems` entries with the source preset. To check a newly added system, expand with `ros2_control:=true use_fake_hardware:=false` and omit `hardware_config`. Inspect the emitted `<ros2_control>` block by system name. The new device must select `mock_components/GenericSystem`. Inherited systems should resolve as they do in the source preset with the same arguments. If an inherited system already requires an external profile for this expansion, check the new system’s explicit plugin in the preset and its joint bindings in the mock expansion.

From a sourced ROS environment, run `bash test/run.sh "$(mktemp -d)"` at the repository root. It builds in the temporary directory and runs the existing test suite. Explicitly expand any newly added non-default visual or collision group and check its resources.

Use the existing model/resource checks in `test/test_models.py`: they discover products under the supported types and presets under `v1/`, `v2/` and `example/`. When creating another preset family, include it in that same discovery loop and expand the new preset explicitly. Add a test if the change introduces generator behavior that these checks do not cover. Report the two preview selectors, the checks actually performed, and any missing data that limits use of the model.
