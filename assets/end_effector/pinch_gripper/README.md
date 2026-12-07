# Pinch gripper

![Pinch gripper](https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/preview.png)

Component `end_effector/pinch_gripper`: use `type: end_effector` and `product: pinch_gripper` in a preset.
Reference points: `grasp_frame`, `camera_mount_point`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=end_effector/pinch_gripper`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

<img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/reference_frames.png" width="560" alt="Numbered reference frames">

Gold arrows show the mounting normals.

1. `grasp_frame`
2. `camera_mount_point` · `+Z`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>ee_base_link</strong><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/base_link.png" width="280" alt="ee_base_link appearance"> | <code>ee_base_link.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/base_link_default.png" width="280" alt="ee_base_link ee_base_link.stl collision, oblique"> | <code>ee_base_link.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/base_link_default_rear.png" width="280" alt="ee_base_link ee_base_link.stl collision, opposite"> |
|  | <code>normal_convex_6parts</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/base_link_normal_convex_6parts.png" width="280" alt="ee_base_link normal_convex_6parts collision, oblique"> | <code>normal_convex_6parts</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/base_link_normal_convex_6parts_rear.png" width="280" alt="ee_base_link normal_convex_6parts collision, opposite"> |
|  | <code>normal_mesh_1part</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/base_link_normal_mesh_1part.png" width="280" alt="ee_base_link normal_mesh_1part collision, oblique"> | <code>normal_mesh_1part</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/base_link_normal_mesh_1part_rear.png" width="280" alt="ee_base_link normal_mesh_1part collision, opposite"> |
| <strong>finger_inner</strong><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link1.png" width="280" alt="finger_inner appearance"> | <code>finger_inner.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link1_default.png" width="280" alt="finger_inner finger_inner.stl collision, oblique"> | <code>finger_inner.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link1_default_rear.png" width="280" alt="finger_inner finger_inner.stl collision, opposite"> |
|  | <code>normal_mesh_4parts</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link1_normal_mesh_4parts.png" width="280" alt="finger_inner normal_mesh_4parts collision, oblique"> | <code>normal_mesh_4parts</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link1_normal_mesh_4parts_rear.png" width="280" alt="finger_inner normal_mesh_4parts collision, opposite"> |
|  | <code>normal_mesh_5parts</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link1_normal_mesh_5parts.png" width="280" alt="finger_inner normal_mesh_5parts collision, oblique"> | <code>normal_mesh_5parts</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link1_normal_mesh_5parts_rear.png" width="280" alt="finger_inner normal_mesh_5parts collision, opposite"> |
| <strong>finger_outer</strong><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link2.png" width="280" alt="finger_outer appearance"> | <code>finger_outer.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link2_default.png" width="280" alt="finger_outer finger_outer.stl collision, oblique"> | <code>finger_outer.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link2_default_rear.png" width="280" alt="finger_outer finger_outer.stl collision, opposite"> |
|  | <code>normal_mesh_4parts</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link2_normal_mesh_4parts.png" width="280" alt="finger_outer normal_mesh_4parts collision, oblique"> | <code>normal_mesh_4parts</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link2_normal_mesh_4parts_rear.png" width="280" alt="finger_outer normal_mesh_4parts collision, opposite"> |
|  | <code>normal_mesh_5parts</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link2_normal_mesh_5parts.png" width="280" alt="finger_outer normal_mesh_5parts collision, oblique"> | <code>normal_mesh_5parts</code><br><img src="https://enactic.github.io/openarm_description/components/end_effector/pinch_gripper/link2_normal_mesh_5parts_rear.png" width="280" alt="finger_outer normal_mesh_5parts collision, opposite"> |
