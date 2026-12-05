# Development

## How to test

Run `test/run.sh` with a build directory in a ROS 2 environment:

```bash
source /opt/ros/jazzy/setup.bash # Use your ROS 2 distribution
test/run.sh /tmp/openarm_description.build
```

You can also use a ROS 2 Docker image like CI does. Run this at the
top directory of this repository:

```bash
docker container run \
  --rm \
  --volume ${PWD}:/source \
  osrf/ros:jazzy-desktop-full \
  /source/test/run.sh /tmp/build
```

## How to check a mesh

Run [check_mesh.py](check_mesh.py) from the repository root with the scale from the expanded URDF. Supply the expected longest dimension in metres with `--max-span` when known.

```bash
uv run dev/check_mesh.py visual assets/arm/openarm_v2.0/meshes/visual/link1.dae --scale 1 1 1
uv run dev/check_mesh.py collision assets/arm/openarm_v2.0/meshes/collision/base_link/base_link.stl
uv run --with open3d dev/check_mesh.py convex assets/arm/openarm_v2.0/meshes/collision/base_link/normal_convex_2parts/base_link_01_plate.stl
```

Use `convex` for an STL declared to be one convex hull. The script is read-only. It checks scale, authored normals and winding, adds topology diagnostics for collision meshes, and enforces the convex hull checks in strict mode. DAE files need an explicit `Z_UP` declaration. You can also use a Python environment with the inline dependencies installed, adding Open3D for the strict checks.

## How to render preview images

`dev/render_previews.py` renders the component images (`assets/<type>/<product>/.preview/preview.png`) and the preset images (`docs/images/presets/`) offscreen with EGL, so it needs a GPU driver with EGL but no display. Run it with [uv](https://docs.astral.sh/uv/) from a ROS environment where this package is built and sourced; `--python /usr/bin/python3` lets the script import `xacro` from ROS:

```bash
source /opt/ros/jazzy/setup.bash # Use your ROS 2 distribution
source ~/ros2_ws/install/setup.bash
uv run --python /usr/bin/python3 dev/render_previews.py                     # everything
uv run --python /usr/bin/python3 dev/render_previews.py sensor/zed v2/cell_bimanual
```

Append `/links` to a component target to regenerate its gallery, e.g. `uv run --python /usr/bin/python3 dev/render_previews.py end_effector/pinch_gripper/links`. Each link with visual and collision geometry gets an appearance view and two opposite views of each collision set, all rendered with a shared orthographic scale and centre for that link. Component overviews and whole-preset images also use orthographic projection, with the orientation from the configured preview view. The renderer also includes alternate split STL sets stored beside an arm or gripper link's single mesh. The corner axes show the orientation of the root frame for components and presets, or the local frame for link views (X red, Y green, Z blue).

The renderer uses the normals stored at DAE face corners, including hard edges and mirrored instances. Faces without usable normals use geometric face normals.

Rerun it for the components and presets your change affects, and commit the images with the change.

## How to release

```bash
git clone git@github.com:enactic/openarm_description.git
cd openarm_description
dev/release.sh ${VERSION} # e.g. dev/release.sh 1.0.0
```
