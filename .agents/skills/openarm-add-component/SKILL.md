---
name: openarm-add-component
description: Add or mount a device in openarm_description from a vendor model, CAD export, or existing component. Use for component YAML, vendor Xacro adapters, assembly presets, and checking the mounted geometry and frames.
---

<!--
Copyright 2026 Enactic, Inc.
SPDX-License-Identifier: Apache-2.0
-->

# Add an OpenArm component

Use the references for the part of the request you are working on. Check the implementation and tests if the documentation disagrees with observed behavior. Correct documentation that affects the requested change and flag unrelated discrepancies in the handoff.

## 1. Identify the change

Identify which outcomes the request covers: standalone preview, mounting in a preset, or control. Choose the component's role and product directory using [component types](../../../docs/components.md#component-types). For a new product, identify its physical mounting datum. For assembly work, identify the preset, parent instance and mounting reference. A request to change the current robot means a new preset copied from the shipped one; leave the shipped preset unchanged. Reuse an existing product directory when mounting another instance. The two B0495 cameras in `presets/v2/default_bimanual.yaml` show how. Ask for clarification if the mounting datum is unclear or if ambiguity about scope would change what you deliver.

## 2. Choose the source, in this order

1. **Installed dependency.** Declare it in `package.xml`. Prefer a released binary for each supported ROS distribution. Pin a source revision when necessary. Verify the affected preset in clean CI and check the release build if it ships that preset. Pass vendor options through the instance's `config`. Use the [adapter interface](../../../docs/component-xacro.md) and the [ZED example](../../../docs/adding-a-component.md#3-a-vendor-model). Check the vendor root is mounted once, mesh URIs resolve, and a second instance has unique names.
2. **Vendored upstream model.** When an installed dependency is impractical, import the product URDF/Xacro and its referenced assets. Preserve frames, inertials and mimic relationships. Adapt paths and names at the boundary. Wrap or convert a complete vendor `<robot>` document before composing it.
3. **Local component YAML.** Use the default generator for CAD-only input or when local configuration is simpler than adapting the upstream model. See the tutorial for a [rigid part](../../../docs/adding-a-component.md#1-a-rigid-part) or a [part with joints](../../../docs/adding-a-component.md#2-a-part-with-joints).

## 3. Check sources and licensing

Verify licensing for the actual meshes, CAD, URDF, measurements and parameter tables you use. Follow [source and license requirements](../../../CONTRIBUTING.md#source-and-license), including compatibility with Apache-2.0 distribution and preservation of required notices. If permission is unclear, pause any import or derivation from that source and ask for a suitably licensed alternative.

For copied or derived upstream assets, keep a manual import script inside the component directory with the source URL, exact commit, input selection and conversions. Rerun it from that revision to verify reproduction. Direct use of an installed dependency needs no import script.

## 4. Describe the device

Use the [component file reference](../../../docs/components.md#directory-layout) for the files the device needs.

- If the component is neither temporary nor a placeholder and you want it listed in the [preview gallery](../../../docs/components.md#preview-images), include a `README.md` describing how to use it.
- Keep stable local keys such as `base_link`, `link1` and `joint1`. Use `name` for exported names and local keys for references such as `mimic.target`.
- Place the root frame on the mounting datum. Put new mounting frames on their mating faces. When known, record the parent face's outward normal as `outward_axis` and check its sign on mirrored instances. URDF generation also works when the field is omitted. For a retained legacy or vendor datum, document its offset from the mating face ([mounting frames](../../../docs/components.md#mounting-frames)). Check mesh units, node transforms and the URDF scale together against a known dimension. Apply the unit conversion once. Author DAE geometry Z-up and explicitly declare `<up_axis>Z_UP</up_axis>`.
- For the same device mounted on both sides, try rigid mounting poses first. For physically handed parts, use their respective variants or scope a true mirror with [`reflect.include`](../../../docs/presets.md#reflect). Inspect an asymmetric feature, positive joint motion and frame orientation on each side. Account for any reflection baked into the mesh.
- Define each link's named collision sets in `config/link/collision_sets.yaml`, including each part's origin and mesh scale or box dimensions. In `config/link/collisions.yaml`, select set names by link for the preset's collision group ([collision sets](../../../docs/components.md#linkcollision_setsyaml)).
- Define attachment points on their owning links. Use `emit: true` for frames that consumers need in the URDF. For cameras, distinguish the mechanical mount, sensor center and optical frame (right/down/forward), and keep available intrinsics with the camera. If finger geometry changes, verify the TCP against both the mount and the fingertips.

## 5. Handle missing data

- A regular preset may include a single rigid sensor without inertials, collision geometry, or both. A single rigid accessory may omit inertials but needs collision geometry. A primitive fitted to the accessory is sufficient.
- For the physical links of a body, base, arm or articulated end effector, check mass, COM and tensor frame, positive principal moments and the inertia triangle inequalities. Pure reference frames carry no mass. Estimate missing inertials from licensed sources only when the user requests or approves it. Record the revision, assumptions and frame, and identify estimates separately from measurements.
- A bounded revolute or prismatic joint needs sourced limits. Check the component configuration and any applicable preset override. If required limits are missing, obtain a reliable source or ask the user before treating the joint as usable. Optional gain, dynamics and initial-pose groups may stay empty or unselected when reliable data is unavailable.
- Put examples, assemblies with placeholder visuals, and those missing required inertia or collision data under `presets/example/`. Shape or dimensions you chose yourself, rather than ones from the user or a source, make the geometry a placeholder. If most links of an articulated part have just one primitive each, inspect the fit. Ask about the intended collision fidelity when it affects preset placement.

## 6. Mount it

Follow the [preset instance and connection fields](../../../docs/presets.md#instance-entries). List the instance in `robot.components` and give it an entry. Set `connection.attach_to` to the parent instance and `parent_reference_point` to the parent's local key. Check the physical mount is free.

Final link names and final joint names must each be unique across instances. Xacro checks the names components declare (including folded links), emitted reference frames and their fixed joints, and the mount joints that are generated and registered; expansion fails on a duplicate. Names inside vendor macros are checked on the final URDF by the model tests. The V2 left arm, gripper and wrist camera share `openarm_left_` and use distinct local names. An arm may be used without an end effector. When `collapse_empty_end` applies, at most one eligible child can consume the terminal empty link.

Place regular assemblies in the existing arm family, including when changing the gripper, camera or base. Use a new directory for a separately maintained product family or one that fits no existing family. Link a new preset's YAML in the [README preset list](../../../README.md#robot-presets). See [preset placement](../../../CONTRIBUTING.md#choose-the-preset-directory).

## 7. Control: default to no change

Read the [system format](../../../docs/presets.md#systems) when control is in scope. Preserve copied preset systems, including omitted plugins. A new device needs a system only when the user wants it controlled. Bind its active joints and explicitly select `mock_components/GenericSystem`. Supply real plugins and driver parameters downstream through `hardware_config`.

A system selecting simulation-only gains or an initial pose marked `if_sim: true` must also set `if_sim: true`. Set `jointN.unit` only for a gain unit that differs from the [joint-coordinate default](../../../docs/ros2-control.md#gain-units).

## 8. Check new meshes

From the repository root, for each added or modified referenced DAE or STL run `uv run dev/check_mesh.py <role> <mesh>` with the scale from the expanded URDF. Supply `--max-span` in meters when a dimension is known. The ordinary checks report normals and winding, and collision mode also reports open or non-manifold edges and isolated fragments. Inspect CAD contact faces and duplicate surfaces in context. A missing or non-Z-up DAE declaration fails the check.

Use `convex` only for an STL declared as a single convex hull. Run `uv run --with open3d` for this mode and resolve failures before accepting that claim. Check each hull separately. Mesh checker dependencies belong to the development environment.

## 9. Verify the changed behavior

Rebuild and source the workspace after adding files so the installed share contains them. Use the commands in the [component tutorial](../../../docs/adding-a-component.md) and run `check_urdf` on each affected output.

- **Product added or changed:** expand the standalone component. Pass `config` if its adapter needs options. Check frames, mesh URIs and dimensions. For moving joints, check direction, limits and mimic motion at both ends and an intermediate position.
- **Assembly changed:** expand the target preset and check final names, parent/child links, the installed pose, and visual/collision alignment. For a mounted camera, verify its optical axis. When reusing a product, focus on the new mounting and frame relationships.
- **Geometry changed:** run the mesh checks in section 8 on the affected assets. Explicitly select and expand any new non-default visual or collision group. When appearance changes, render the affected targets from the repository root, e.g. `uv run --python /usr/bin/python3 dev/render_previews.py sensor/b0495 v2/default_bimanual`. See the [rendering guide](../../../dev/README.md#how-to-render-preview-images).
- **Reference points changed:** use the component’s `/frames` target to regenerate the numbered view; the preview site lists the point numbers, so do not copy them into the README.
- **System added:** expand with `ros2_control:=true use_fake_hardware:=false` and omit `hardware_config`. Verify the new system by name and compare inherited systems against the source preset under the same arguments. If the source preset itself needs an external profile, inspect the new system's explicit mock plugin and verify its joint bindings in mock expansion.
- **Collision set outside the shipped groups:** select the set for its link in a temporary group and check the resulting URDF.
- For a repository change, run the [existing model tests](../../../dev/README.md#how-to-test). Extend coverage when new generator behavior would otherwise go unchecked.

## 10. Handoff

Give the preview selector for each affected entry point (`component:=…`, `robot_preset:=…`), the checks performed and their results. For upstream inputs, identify the source, revision, license and reason for any fallback. Call out missing or estimated data and what that limits for this device. Record user decisions when they affect the mounting datum, estimates, asset source or collision fidelity.
