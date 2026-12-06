# Pinch gripper

![Pinch gripper](.preview/preview.png)

Component `end_effector/pinch_gripper`: use `type: end_effector` and `product: pinch_gripper` in a preset.
Reference points: `grasp_frame`, `camera_mount_point`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=end_effector/pinch_gripper`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

<img src=".preview/reference_frames.png" width="560" alt="Numbered reference frames">

Gold arrows show the mounting normals.

1. `grasp_frame`
2. `camera_mount_point` · `+Z`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>ee_base_link</strong><br><img src=".preview/base_link.png" width="280" alt="ee_base_link appearance"> | <code>ee_base_link.stl</code><br><img src=".preview/base_link_default.png" width="280" alt="ee_base_link ee_base_link.stl collision, oblique"> | <code>ee_base_link.stl</code><br><img src=".preview/base_link_default_rear.png" width="280" alt="ee_base_link ee_base_link.stl collision, opposite"> |
|  | <code>normal_mesh_1part</code><br><img src=".preview/base_link_split_fingers_5parts.png" width="280" alt="ee_base_link normal_mesh_1part collision, oblique"> | <code>normal_mesh_1part</code><br><img src=".preview/base_link_split_fingers_5parts_rear.png" width="280" alt="ee_base_link normal_mesh_1part collision, opposite"> |
|  | <code>normal_convex_6parts</code><br><img src=".preview/base_link_normal_convex_6parts.png" width="280" alt="ee_base_link normal_convex_6parts, oblique"> | <code>normal_convex_6parts</code><br><img src=".preview/base_link_normal_convex_6parts_rear.png" width="280" alt="ee_base_link normal_convex_6parts, opposite"> |
| <strong>finger_inner</strong><br><img src=".preview/link1.png" width="280" alt="finger_inner appearance"> | <code>finger_inner.stl</code><br><img src=".preview/link1_default.png" width="280" alt="finger_inner finger_inner.stl collision, oblique"> | <code>finger_inner.stl</code><br><img src=".preview/link1_default_rear.png" width="280" alt="finger_inner finger_inner.stl collision, opposite"> |
|  | <code>normal_mesh_5parts</code><br><img src=".preview/link1_split_fingers_5parts.png" width="280" alt="finger_inner normal_mesh_5parts collision, oblique"> | <code>normal_mesh_5parts</code><br><img src=".preview/link1_split_fingers_5parts_rear.png" width="280" alt="finger_inner normal_mesh_5parts collision, opposite"> |
|  | <code>normal_mesh_4parts</code><br><img src=".preview/link1_normal_mesh_4parts.png" width="280" alt="finger_inner normal_mesh_4parts, oblique"> | <code>normal_mesh_4parts</code><br><img src=".preview/link1_normal_mesh_4parts_rear.png" width="280" alt="finger_inner normal_mesh_4parts, opposite"> |
| <strong>finger_outer</strong><br><img src=".preview/link2.png" width="280" alt="finger_outer appearance"> | <code>finger_outer.stl</code><br><img src=".preview/link2_default.png" width="280" alt="finger_outer finger_outer.stl collision, oblique"> | <code>finger_outer.stl</code><br><img src=".preview/link2_default_rear.png" width="280" alt="finger_outer finger_outer.stl collision, opposite"> |
|  | <code>normal_mesh_5parts</code><br><img src=".preview/link2_split_fingers_5parts.png" width="280" alt="finger_outer normal_mesh_5parts collision, oblique"> | <code>normal_mesh_5parts</code><br><img src=".preview/link2_split_fingers_5parts_rear.png" width="280" alt="finger_outer normal_mesh_5parts collision, opposite"> |
|  | <code>normal_mesh_4parts</code><br><img src=".preview/link2_normal_mesh_4parts.png" width="280" alt="finger_outer normal_mesh_4parts, oblique"> | <code>normal_mesh_4parts</code><br><img src=".preview/link2_normal_mesh_4parts_rear.png" width="280" alt="finger_outer normal_mesh_4parts, opposite"> |
