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

## How to define collision sets

In a component’s `config/link/collision_sets.yaml`, give each link a name for each collision alternative. Each set is a single entry or an ordered list of entries with their own `origin` and mesh or box `geometry`. For mesh entries, `geometry.scale` converts the mesh units to metres.

The component’s `config/link/collisions.yaml` maps each preset-selectable group to the set names for its links. For example, the V2 arm’s `split_isaac` group selects `symp_convex_3parts` for `link2`. Multiple groups can select the same set. See the [V2 collision sets](../assets/arm/openarm_v2.0/config/link/collision_sets.yaml) and [V2 collision groups](../assets/arm/openarm_v2.0/config/link/collisions.yaml).

## How to check a mesh

Run [check_mesh.py](check_mesh.py) from the repository root with the scale from the expanded URDF. Supply the expected longest dimension in metres with `--max-span` when known.

```bash
uv run dev/check_mesh.py visual assets/arm/openarm_v2.0/meshes/visual/link1.dae --scale 1 1 1
uv run dev/check_mesh.py collision assets/arm/openarm_v2.0/meshes/collision/base_link/base_link.stl
uv run --with open3d dev/check_mesh.py convex assets/arm/openarm_v2.0/meshes/collision/base_link/normal_convex_2parts/base_link_01_plate.stl
```

Use `convex` for an STL declared to be one convex hull. The script is read-only. It checks scale, authored normals and winding, adds topology diagnostics for collision meshes, and enforces the convex hull checks in strict mode. DAE files need an explicit `Z_UP` declaration. You can also use a Python environment with the inline dependencies installed, adding Open3D for the strict checks.

## How to release

```bash
git clone git@github.com:enactic/openarm_description.git
cd openarm_description
dev/release.sh ${VERSION} # e.g. dev/release.sh 1.0.0
```
