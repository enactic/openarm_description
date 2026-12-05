# OpenArm V1.0 body

![OpenArm V1.0 body](.preview/preview.png)

Component `body/v1.0`: use `type: body` and `product: v1.0` in a preset.
Reference points: `left_arm_mount_point`, `right_arm_mount_point`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=body/v1.0`. The file formats are described in [Components](../../../docs/components.md).

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>link0</strong><br><img src=".preview/base_link.png" width="280" alt="link0 appearance"> | <code>symp_convex_6parts</code><br><img src=".preview/base_link_default.png" width="280" alt="link0 symp_convex_6parts collision, oblique"> | <code>symp_convex_6parts</code><br><img src=".preview/base_link_default_rear.png" width="280" alt="link0 symp_convex_6parts collision, opposite"> |
|  | <code>normal_convex_6parts</code><br><img src=".preview/base_link_split_normal_6parts.png" width="280" alt="link0 normal_convex_6parts collision, oblique"> | <code>normal_convex_6parts</code><br><img src=".preview/base_link_split_normal_6parts_rear.png" width="280" alt="link0 normal_convex_6parts collision, opposite"> |
|  | <code>body_link0_symp.stl</code><br><img src=".preview/base_link_single_symp.png" width="280" alt="link0 body_link0_symp.stl collision, oblique"> | <code>body_link0_symp.stl</code><br><img src=".preview/base_link_single_symp_rear.png" width="280" alt="link0 body_link0_symp.stl collision, opposite"> |
