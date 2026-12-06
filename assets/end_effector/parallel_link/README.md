# Parallel-link gripper

![Parallel-link gripper](.preview/preview.png)

Component `end_effector/parallel_link`: use `type: end_effector` and `product: parallel_link` in a preset.
Reference points: `hand_tcp`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=end_effector/parallel_link`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

<img src=".preview/reference_frames.png" width="560" alt="Numbered reference frames">

1. `hand_tcp`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>link7</strong><br><img src=".preview/base_link.png" width="280" alt="link7 appearance"> | <img src=".preview/base_link_default.png" width="280" alt="link7 collision, oblique"> | <img src=".preview/base_link_default_rear.png" width="280" alt="link7 collision, opposite"> |
| <strong>hand</strong><br><img src=".preview/link1.png" width="280" alt="hand appearance"> | <img src=".preview/link1_default.png" width="280" alt="hand collision, oblique"> | <img src=".preview/link1_default_rear.png" width="280" alt="hand collision, opposite"> |
| <strong>right_finger</strong><br><img src=".preview/link2.png" width="280" alt="right_finger appearance"> | <img src=".preview/link2_default.png" width="280" alt="right_finger collision, oblique"> | <img src=".preview/link2_default_rear.png" width="280" alt="right_finger collision, opposite"> |
| <strong>left_finger</strong><br><img src=".preview/link3.png" width="280" alt="left_finger appearance"> | <img src=".preview/link3_default.png" width="280" alt="left_finger collision, oblique"> | <img src=".preview/link3_default_rear.png" width="280" alt="left_finger collision, opposite"> |
