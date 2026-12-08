# How to contribute

## Did you find a bug?

Please report it to [GitHub Issues](https://github.com/enactic/openarm_description/issues/new?template=1-bug-report.yml)!

## Did you have a feature request?

Please share it to [GitHub Issues](https://github.com/enactic/openarm_description/issues/new?template=2-feature-request.yml)!

## Did you write a patch?

Please open a pull request with it!

Please make sure to review [our license](https://github.com/enactic/openarm_description/blob/main/LICENSE.txt) before you open a pull request.

If your patch adds a component or changes a model, go through the checklist below. [Adding a component](docs/adding-a-component.md) shows the steps in detail.

### Source and license

This project distributes its robot descriptions, meshes, and configuration data under the [Apache License 2.0](LICENSE.txt). When a vendor's ROS description package provides the model, prefer using it as an installed dependency. See [Adding a vendor model](docs/adding-a-component.md#3-a-vendor-model).

- [ ] The PR identifies each external source, the revision used, and the license or permission covering the specific material, including CAD, meshes, URDF/Xacro, and data taken from measurements or datasheets.
- [ ] The terms for any material copied or adapted into the repository permit its use and redistribution with this Apache-2.0 project. The contribution includes any required license text, attribution, notices, and statements of modification.
- [ ] For files copied or converted from an upstream repository, I reproduced the submitted files with the import script in the component directory. The script records the upstream URL and exact commit SHA.

If the terms are unclear, ask in an issue before importing or adapting the material.

### Missing data

- [ ] Inertials, collision geometry, joint limits, gains and initial positions come from a source (CAD, measurement, datasheet). Values without a source are left out, not guessed.
- [ ] Any estimated values are described in the pull request: what they are based on, and the assumptions about material, mass and reference frame.

For a regular preset, physical links need inertials and collision geometry. A `sensor` consisting of one rigid body may omit either or both. A rigid `accessory` may omit inertials and needs collision geometry, which can be a fitted box.

### Choose the preset directory

- [ ] A custom variant has its own preset. Any edit to a shipped preset is intended for all users of that preset.
- [ ] Demonstrations and assemblies with placeholder visuals or missing [required physical data](#missing-data) are under `presets/example/`. Other presets belong to the corresponding arm family. A new family directory is for a separately maintained family or an assembly that fits no existing one.
- [ ] The [Robot presets list](README.md#robot-presets) links to each new preset's YAML file.

### Mounting frames

- [ ] Place new mounting frames on their mating faces. If a part retains a vendor or historical datum, identify the face and document any offset. See [Mounting frames](docs/components.md#mounting-frames).
- [ ] (Optional) Where the mounting direction is known, record `outward_axis` and check it against the parent's mating face in the point's local frame.

### Control

- [ ] Any changes to `systems` in a copied preset are needed for the new assembly or its intended control behavior.
- [ ] Each new `ros2_control` system in the preset explicitly selects `mock_components/GenericSystem` so its joint interfaces can be tested without the device or its driver.
  For real hardware, prefer defining the system with its hardware plugin and driver parameters in the downstream control package and passing it via [`hardware_config`](docs/ros2-control.md#hardware-configuration).

### Checks

- [ ] For each new or changed mesh, [`dev/check_mesh.py`](dev/README.md#how-to-check-a-mesh) run with its URDF scale reports no `FAIL`. `WARN` lines are advisory; fix them where they matter for the part. Check an STL declared as one convex hull in `convex` mode, which treats warnings as failures. If a dimension of the part is known, pass it as `--max-span`.
- [ ] The component expands on its own (`urdf/component.urdf.xacro component:=<type>/<product>`), and the preset expands (`urdf/openarm.urdf.xacro robot_preset:=<group>/<name>`). `check_urdf` accepts both outputs.
- [ ] In RViz (`display_openarm.launch.py`), mounting surfaces meet, visual and collision geometry line up, and every moving joint turns the right way and stops at its limits.
- [ ] (Optional) When the appearance changes, the pull request links the preview site of the branch. See [How to publish previews from your fork](dev/README.md#how-to-publish-previews-from-your-fork).
- [ ] `bash test/run.sh "$(mktemp -d)"` passes.
- [ ] `pre-commit run --all-files` passes (CI runs it).
- [ ] The documentation in `docs/` matches the change.

## Others?

Please share it on [Discord](https://discord.gg/FsZaZ4z3We) or [GitHub Discussions](https://github.com/enactic/openarm_description/discussions)!
