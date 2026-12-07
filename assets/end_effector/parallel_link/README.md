# Parallel-link gripper

![Parallel-link gripper](https://enactic.github.io/openarm_description/components/end_effector/parallel_link/preview.png)

Component `end_effector/parallel_link`: use `type: end_effector` and `product: parallel_link` in a preset.
Reference points: `hand_tcp`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=end_effector/parallel_link`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

<img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/reference_frames.png" width="560" alt="Numbered reference frames">

1. `hand_tcp`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>link7</strong><br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/base_link.png" width="280" alt="link7 appearance"> | <code>link7.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/base_link_default.png" width="280" alt="link7 link7.stl collision, oblique"> | <code>link7.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/base_link_default_rear.png" width="280" alt="link7 link7.stl collision, opposite"> |
| <strong>hand</strong><br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/link1.png" width="280" alt="hand appearance"> | <code>hand.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/link1_default.png" width="280" alt="hand hand.stl collision, oblique"> | <code>hand.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/link1_default_rear.png" width="280" alt="hand hand.stl collision, opposite"> |
| <strong>right_finger</strong><br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/link2.png" width="280" alt="right_finger appearance"> | <code>finger.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/link2_default.png" width="280" alt="right_finger finger.stl collision, oblique"> | <code>finger.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/link2_default_rear.png" width="280" alt="right_finger finger.stl collision, opposite"> |
| <strong>left_finger</strong><br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/link3.png" width="280" alt="left_finger appearance"> | <code>finger.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/link3_default.png" width="280" alt="left_finger finger.stl collision, oblique"> | <code>finger.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/end_effector/parallel_link/link3_default_rear.png" width="280" alt="left_finger finger.stl collision, opposite"> |
