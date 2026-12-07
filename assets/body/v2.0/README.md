# OpenArm V2.0 body

![OpenArm V2.0 body](https://enactic.github.io/openarm_description/components/body/v2.0/preview.png)

Component `body/v2.0`: use `type: body` and `product: v2.0` in a preset.
Reference points: `left_arm_mount_point`, `right_arm_mount_point`, `arm_origin`, `camera_mount_point`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=body/v2.0`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

| Detail areas | Reference frames |
| --- | --- |
| <img src="https://enactic.github.io/openarm_description/components/body/v2.0/reference_frames_locator.png" width="350" alt="Detail areas in the component overview"> | <img src="https://enactic.github.io/openarm_description/components/body/v2.0/reference_frames.png" width="420" alt="Numbered reference frames"> |

Gold arrows show the mounting normals.

1. `left_arm_mount_point` · `+Y`
2. `right_arm_mount_point` · `-Y`
3. `arm_origin`
4. `camera_mount_point` · `+X`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>link0</strong><br><img src="https://enactic.github.io/openarm_description/components/body/v2.0/base_link.png" width="280" alt="link0 appearance"> | <code>normal_convex_6parts</code><br><img src="https://enactic.github.io/openarm_description/components/body/v2.0/base_link_normal_convex_6parts.png" width="280" alt="link0 normal_convex_6parts collision, oblique"> | <code>normal_convex_6parts</code><br><img src="https://enactic.github.io/openarm_description/components/body/v2.0/base_link_normal_convex_6parts_rear.png" width="280" alt="link0 normal_convex_6parts collision, opposite"> |
|  | <code>symp_convex_6parts</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/body/v2.0/base_link_symp_convex_6parts.png" width="280" alt="link0 symp_convex_6parts collision, oblique"> | <code>symp_convex_6parts</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/body/v2.0/base_link_symp_convex_6parts_rear.png" width="280" alt="link0 symp_convex_6parts collision, opposite"> |
