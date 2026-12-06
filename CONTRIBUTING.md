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

Everything in this repository is distributed under the Apache License 2.0. This includes meshes and the values in configuration files.

- [ ] For every external input you used (meshes, URDF/Xacro, CAD, measurements, datasheet values), you know which license covers those specific files, and it allows redistribution under Apache-2.0. Required attribution and notice files are kept.
- [ ] The pull request description names each source, its revision and its license.
- [ ] If the maker publishes a ROS description package, the component uses the installed package rather than a copy of its files. `sensor/zed` is the example: `package.xml` depends on `zed_description`, and CI pins its commit in `.github/workflows/test.yaml`.
- [ ] If you copied or converted files from an upstream repository, the component directory contains a script that regenerates them from that repository. The script records the repository URL and the exact commit SHA, and you have rerun it from that commit.

If the license is unclear, ask in an issue before opening the pull request.

### Missing data

- [ ] Inertials, collision geometry, joint limits, gains and initial positions come from a source (CAD, measurement, datasheet). Values without a source are left out, not guessed.
- [ ] Any estimated values are described in the pull request: what they are based on, and the assumptions about material, mass and reference frame.

An optional group can stay empty: B0495 uses `default: {}` for collisions and `{}` for its inertials.

### Choose the preset directory

- [ ] For your own robot or a variant, copy the closest shipped preset and edit the copy. Update a shipped preset directly when changing or correcting the published assembly itself.
- [ ] Use `presets/example/` for an example assembly, an assembly with placeholder visuals, or while required inertia or collision data is missing. Geometry is a placeholder when its shape or dimensions were made up while adding it, for example by a coding agent, rather than taken from CAD, a drawing, a measurement or dimensions given by the requester.
- [ ] A rigid `sensor` may go in `presets/v1/` or `presets/v2/` without inertials or collision geometry.
- [ ] A rigid `accessory` may go there without inertials, but needs collision geometry; a simple box fitted to the part is enough.
- [ ] Every other part needs inertials and collision geometry before it goes in `v1/` or `v2/`.
- [ ] Put a regular assembly in the family of its arm (`v1/` or `v2/`). A different gripper, sensor or base stays in that family, as in `presets/v2/cell_bimanual.yaml`. If you create a new family directory, add it to the preset loop in `test/test_models.py`.

### Mounting frames

- [ ] Place new mounting frames on their mating faces. If a part retains a vendor or historical datum, identify the face and document any offset. See [Mounting frames](docs/components.md#mounting-frames).
- [ ] (Optional) Where the mounting direction is known, record `outward_axis` and check it against the parent's mating face in the point's local frame.

### Control

- [ ] A preset copied from another keeps its `systems` section as it was.
- [ ] A new part is left out of `systems` unless the change is about controlling it. If it is added, its system sets `plugin: mock_components/GenericSystem` explicitly.
- [ ] Real hardware plugins and driver parameters stay in the downstream control package, passed in through [`hardware_config`](docs/ros2-control.md#hardware-configuration). This package does not depend on drivers.

### Checks

- [ ] For each new or changed mesh, [`dev/check_mesh.py`](dev/README.md#how-to-check-a-mesh) run with its URDF scale reports no `FAIL`. `WARN` lines are advisory; fix them where they matter for the part. Check an STL declared as one convex hull in `convex` mode, which treats warnings as failures. If a dimension of the part is known, pass it as `--max-span`.
- [ ] The component expands on its own (`urdf/component.urdf.xacro component:=<type>/<product>`), and the preset expands (`urdf/openarm.urdf.xacro robot_preset:=<group>/<name>`). `check_urdf` accepts both outputs.
- [ ] In RViz (`display_openarm.launch.py`), mounting surfaces meet, visual and collision geometry line up, and every moving joint turns the right way and stops at its limits.
- [ ] `bash test/run.sh "$(mktemp -d)"` passes.
- [ ] `pre-commit run --all-files` passes (CI runs it).
- [ ] The documentation in `docs/` matches the change.

## Others?

Please share it on [Discord](https://discord.gg/FsZaZ4z3We) or [GitHub Discussions](https://github.com/enactic/openarm_description/discussions)!
