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

In a component's `config/link/collision_sets.yaml`, give each link a name for each collision alternative. Each set is a single entry or an ordered list of entries with their own `origin` and mesh or box `geometry`. For mesh entries, `geometry.scale` converts the mesh units to meters.

The component's `config/link/collisions.yaml` maps each preset-selectable group to the set names for its links. For example, the V2 arm's `split_isaac` group selects `symp_convex_3parts` for `link2`. Multiple groups can select the same set. See the [V2 collision sets](../assets/arm/openarm_v2.0/config/link/collision_sets.yaml) and [V2 collision groups](../assets/arm/openarm_v2.0/config/link/collisions.yaml).

## How to check a mesh

Run [check_mesh.py](check_mesh.py) from the repository root with the scale from the expanded URDF. Supply the expected longest dimension in meters with `--max-span` when known.

```bash
uv run dev/check_mesh.py visual assets/arm/openarm_v2.0/meshes/visual/link1.dae --scale 1 1 1
uv run dev/check_mesh.py collision assets/arm/openarm_v2.0/meshes/collision/base_link/base_link.stl
uv run --with open3d dev/check_mesh.py convex assets/arm/openarm_v2.0/meshes/collision/base_link/normal_convex_2parts/base_link_01_plate.stl
```

Use `convex` for an STL declared to be one convex hull. The script is read-only. It checks scale, authored normals and winding, adds topology diagnostics for collision meshes, and enforces the convex hull checks in strict mode. DAE files need an explicit `Z_UP` declaration. You can also use a Python environment with the inline dependencies installed, adding Open3D for the strict checks.

## How to render preview images

`dev/render_previews.py` renders the component images (`previews/components/<type>/<product>/preview.png`) and the preset images (`previews/presets/<group>/<name>.png`) offscreen with EGL, using a hardware or software OpenGL driver. Run it with [uv](https://docs.astral.sh/uv/) from a ROS environment where this package is built and sourced; `--python /usr/bin/python3` lets the script import `xacro` from ROS:

```bash
source /opt/ros/jazzy/setup.bash # Use your ROS 2 distribution
source ~/ros2_ws/install/setup.bash
uv run --python /usr/bin/python3 dev/render_previews.py                     # everything
uv run --python /usr/bin/python3 dev/render_previews.py sensor/zed v2/cell_bimanual
```

Append `/links` to a component target to regenerate its gallery, e.g. `uv run --python /usr/bin/python3 dev/render_previews.py end_effector/pinch_gripper/links`. Each link with visual and collision geometry gets an appearance view and two opposite views of each collision set, all rendered with a shared orthographic scale and center for that link. Component overviews and whole-preset images also use orthographic projection, with the orientation from the configured preview view. The gallery takes the default collision from the expanded URDF and the other named sets from `config/link/collision_sets.yaml`, including sets unused by a preset. Each entry supplies its own origin and mesh scale or box size. Equivalent sets share one row. Components without a catalogue, including vendor models, use their assembled collisions. The corner axes show the orientation of the root frame for components and presets, or the local frame for link views (X red, Y green, Z blue).

Append `/frames` to render a component's numbered reference frames, for example:

```bash
uv run --python /usr/bin/python3 dev/render_previews.py body/cell/frames
```

After changing the mesh or camera, render the component overview first; locator boxes are drawn on that image. The frames target writes `reference_frames.png` and, for detail views, `reference_frames_locator.png` next to the component overview. The command prints the point numbers and writes them to `frames.json` for the preview site. It reads the component's reference points and includes camera optical frames from the URDF. Gold arrows show declared mounting normals. A readable overview stays in one panel; separated clusters of projected points get their own detail panels. [focus.yaml](focus.yaml) optionally sets their physical half-height in meters. The frames target uses the same EGL renderer as the component previews and labels frames with DejaVu Sans (`fonts-dejavu-core` on Ubuntu).

Append `_grasp_frame` to a preset target to show its emitted grasp frames. The full gallery includes this view for the default preset.

The renderer uses the normals stored at DAE face corners, including hard edges and mirrored instances. Faces without usable normals use geometric face normals.

Every pull request builds a `preview-gallery` artifact. Download it from the **Preview gallery** workflow, extract it and open `index.html` to inspect that revision. To show it without a download, [publish previews from your fork](#how-to-publish-previews-from-your-fork). A push to `main` publishes the same gallery to [GitHub Pages](https://enactic.github.io/openarm_description/). Its front page is `README.md` with a preview image added to each preset row. Each component page is the component README followed by its overview, reference frames and link previews, generated from the images and the `frames.json` and `links.json` files that the renderer writes next to them. Commit the model, rendering settings and Markdown. The generated PNGs are ignored.

`previews/` is ignored by Git and has the layout of the published site. Pass `--output` to write somewhere else. To build the browsable gallery locally, render all targets, then run `uv run dev/build_preview_gallery.py /tmp/openarm-gallery` (`--previews` reads images from another directory).

## How to publish previews from your fork

Reviewers can see the preview site of your branch without downloading the `preview-gallery` artifact. Set up your fork once:

1. Enable Actions in your fork.
2. In **Settings → Pages**, set **Source** to **GitHub Actions**.
3. In **Settings → Environments → github-pages**, set **Deployment branches and tags** to **No restriction**. The `github-pages` environment appears after step 2 and by default accepts only the default branch, so a push of any other branch fails to deploy.

Each push then publishes the site to `https://<owner>.github.io/openarm_description/`. Link it in the pull request. The site shows the branch that was pushed last. Forks without GitHub Pages do not render or publish on push.

## How to release

```bash
git clone git@github.com:enactic/openarm_description.git
cd openarm_description
dev/release.sh ${VERSION} # e.g. dev/release.sh 1.0.0
```
