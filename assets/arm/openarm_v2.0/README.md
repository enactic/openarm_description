# OpenArm V2.0 Base Arm

![OpenArm V2.0 Base Arm](.preview/preview.png)

Component `arm/openarm_v2.0`: use `type: arm` and `product: openarm_v2.0` in a preset.
Reference points: `ee_mount_point`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=arm/openarm_v2.0`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

| Detail areas | Reference frames |
| --- | --- |
| <img src=".preview/reference_frames_locator.png" width="350" alt="Detail areas in the component overview"> | <img src=".preview/reference_frames.png" width="420" alt="Numbered reference frames"> |

Gold arrows show the mounting normals.

1. `ee_mount_point` · `+X`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>base_link</strong><br><img src=".preview/base_link.png" width="280" alt="base_link appearance"> | <img src=".preview/base_link_split_isaac.png" width="280" alt="base_link collision, oblique"> | <img src=".preview/base_link_split_isaac_rear.png" width="280" alt="base_link collision, opposite"> |
| <strong>link1</strong><br><img src=".preview/link1.png" width="280" alt="link1 appearance"> | <img src=".preview/link1_split_isaac.png" width="280" alt="link1 collision, oblique"> | <img src=".preview/link1_split_isaac_rear.png" width="280" alt="link1 collision, opposite"> |
| <strong>link2</strong><br><img src=".preview/link2.png" width="280" alt="link2 appearance"> | <code>symp_convex_3parts</code><br><img src=".preview/link2_split_isaac.png" width="280" alt="link2 symp_convex_3parts collision, oblique"> | <code>symp_convex_3parts</code><br><img src=".preview/link2_split_isaac_rear.png" width="280" alt="link2 symp_convex_3parts collision, opposite"> |
|  | <code>normal_convex_3parts</code><br><img src=".preview/link2_normal_convex_3parts.png" width="280" alt="link2 normal_convex_3parts, oblique"> | <code>normal_convex_3parts</code><br><img src=".preview/link2_normal_convex_3parts_rear.png" width="280" alt="link2 normal_convex_3parts, opposite"> |
| <strong>link3</strong><br><img src=".preview/link3.png" width="280" alt="link3 appearance"> | <code>symp_convex_3parts</code><br><img src=".preview/link3_split_isaac.png" width="280" alt="link3 symp_convex_3parts collision, oblique"> | <code>symp_convex_3parts</code><br><img src=".preview/link3_split_isaac_rear.png" width="280" alt="link3 symp_convex_3parts collision, opposite"> |
|  | <code>normal_convex_3parts</code><br><img src=".preview/link3_normal_convex_3parts.png" width="280" alt="link3 normal_convex_3parts, oblique"> | <code>normal_convex_3parts</code><br><img src=".preview/link3_normal_convex_3parts_rear.png" width="280" alt="link3 normal_convex_3parts, opposite"> |
| <strong>link4</strong><br><img src=".preview/link4.png" width="280" alt="link4 appearance"> | <img src=".preview/link4_split_isaac.png" width="280" alt="link4 collision, oblique"> | <img src=".preview/link4_split_isaac_rear.png" width="280" alt="link4 collision, opposite"> |
| <strong>link5</strong><br><img src=".preview/link5.png" width="280" alt="link5 appearance"> | <code>normal_convex_9parts</code><br><img src=".preview/link5_split_isaac.png" width="280" alt="link5 normal_convex_9parts collision, oblique"> | <code>normal_convex_9parts</code><br><img src=".preview/link5_split_isaac_rear.png" width="280" alt="link5 normal_convex_9parts collision, opposite"> |
|  | <code>normal_convex_9parts_chamfered</code><br><img src=".preview/link5_normal_convex_9parts_chamfered.png" width="280" alt="link5 normal_convex_9parts_chamfered, oblique"> | <code>normal_convex_9parts_chamfered</code><br><img src=".preview/link5_normal_convex_9parts_chamfered_rear.png" width="280" alt="link5 normal_convex_9parts_chamfered, opposite"> |
|  | <code>normal_mesh_3parts</code><br><img src=".preview/link5_normal_mesh_3parts.png" width="280" alt="link5 normal_mesh_3parts, oblique"> | <code>normal_mesh_3parts</code><br><img src=".preview/link5_normal_mesh_3parts_rear.png" width="280" alt="link5 normal_mesh_3parts, opposite"> |
| <strong>link6</strong><br><img src=".preview/link6.png" width="280" alt="link6 appearance"> | <img src=".preview/link6_split_isaac.png" width="280" alt="link6 collision, oblique"> | <img src=".preview/link6_split_isaac_rear.png" width="280" alt="link6 collision, opposite"> |
