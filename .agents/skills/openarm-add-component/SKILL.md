---
name: openarm-add-component
description: Add or mount a device in openarm_description from a vendor model, CAD export, or existing component. Use for component YAML, vendor Xacro adapters, assembly presets, and checking the mounted geometry and frames.
---

# Add an OpenArm component

## Choose the change

Start with the requested assembly preset and its parent component. Identify the product, which physical mounting datum the user means, and whether the request covers standalone preview, an assembled model, or control. Choose an existing type: `arm`, `body`, `end_effector`, `sensor` or `accessory`. Paths below are relative to the repository root.

| What the user has | Where to work | Example to inspect |
| --- | --- | --- |
| A product already in `assets/<type>/<product>/` | Add or update its instance in the preset. Reuse the asset directory. | The two B0495 instances in `presets/v2/default_bimanual.yaml` |
| Meshes and a link/joint tree, including a single rigid part | Use the YAML generator. A default `accessory` has one link and zero internal joints. | `assets/accessory/zed_mount/`, `assets/sensor/b0495/`, `assets/end_effector/parallel_link/` |
| A vendor Xacro or generation rules the YAML generator cannot express | Put the adapter in the product's `urdf/component.xacro`. Implement the required `describe_component` and/or `emit_component` interface. The loader finds it by convention. | `assets/sensor/zed/urdf/component.xacro`, and “Components with their own Xacro” in the root README |

For vendor assets, identify the source revision, units, and redistribution terms before importing them. Keep any repeatable import tool with the component. A component-owned adapter can also reference an installed vendor package. If geometry is the only source, proceed with the supported visual work and identify missing measurements. Distinguish measured, vendor-specified, estimated and unknown values in the handoff.

## Describe the device

- Use the mounting datum to place the root frame. Express mesh scale and visual/collision origins relative to the owning link. Verify a known dimension and the direction of a recognizable feature. Apply the CAD-to-link transform once. For COLLADA, check that the up-axis declaration agrees with the coordinates.
- For the default generator, follow `assets/common/components.xacro` when selecting files. It reads `config/struct/{topology,reference_points}.yaml`, `config/link/{visuals,collisions}.yaml` and the selected `config/inertials/<profile>.yaml`. Supply a complete `default` geometry group. A visual-only sensor can use `default: {}` for collision and `{}` for nominal inertials, as B0495 does.
- Keep stable local keys (`base_link`, `link1`, `joint1`, …) in topology and cross-references. Use optional `name` for the exported local name and the preset's instance `prefix` for disambiguation. For internal joints supply origins, axes and limits in `config/joint/`; a follower joint's `mimic.target` names the driving joint's local key in topology.
- Put attachment references on their owning links. Mark frames needed by downstream consumers with `emit: true`. For cameras, distinguish the mechanical mount, the physical sensor center and the optical frame (right/down/forward). Keep available intrinsics with the camera. For grippers, measure TCP position from the mounting datum **and** relative to the fingertips when changing finger geometry.
- Add control bindings when the task includes control and the active joints and mapping are known. Model motion and mimic relationships can be previewed independently. Keep guesses about motor IDs, gains and calibration out of the device definition.

## Mount it

List the instance in `robot.components` after its parent. Set `type`, `product`, `enabled`, `inertials`, and `prefix` on its preset entry. Use `config: null` or a mapping of device-specific options. Connect it with `connection.attach_to` (the parent **instance**) and `parent_reference_point` (the parent's **local reference key**). Check for another device already occupying that mount. Put a new demonstration assembly in `presets/example/` when an example is requested.

For example, trace `secondary_arm_end_effector_camera` in `presets/v2/default_bimanual.yaml`: the parent gripper supplies `camera_mount_point`; the B0495 supplies its base link and optical frame. Reusing a camera on the opposite wrist calls for checking its installed orientation. Reflect its geometry only if the actual device is handed.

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

Use the existing model/resource checks in `test/test_models.py`: they discover products under the supported types and presets under `v1/`, `v2/` and `example/`. Add a test if the change introduces generator behavior that these checks do not cover. Report the two preview selectors, the checks actually performed, and any missing data that limits use of the model.
