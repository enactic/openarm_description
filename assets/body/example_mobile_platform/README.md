# Example mobile platform

![Example mobile platform](.preview/preview.png)

Component `body/example_mobile_platform`: use `type: body` and `product: example_mobile_platform` in a preset.
Reference points: `arm_origin`, `left_arm_mount_point`, `right_arm_mount_point`, `column_top_mount_point`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=body/example_mobile_platform`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

| Detail areas | Reference frames |
| --- | --- |
| <img src=".preview/reference_frames_locator.png" width="350" alt="Detail areas in the component overview"> | <img src=".preview/reference_frames.png" width="420" alt="Numbered reference frames"> |

Gold arrows show the mounting normals.

1. `arm_origin`
2. `left_arm_mount_point` · `+Y`
3. `right_arm_mount_point` · `-Y`
4. `column_top_mount_point` · `+Z`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>base_link</strong><br><img src=".preview/base_link.png" width="280" alt="base_link appearance"> | <img src=".preview/base_link_default.png" width="280" alt="base_link collision, oblique"> | <img src=".preview/base_link_default_rear.png" width="280" alt="base_link collision, opposite"> |
| <strong>front_left_steer_link</strong><br><img src=".preview/link1.png" width="280" alt="front_left_steer_link appearance"> | <img src=".preview/link1_default.png" width="280" alt="front_left_steer_link collision, oblique"> | <img src=".preview/link1_default_rear.png" width="280" alt="front_left_steer_link collision, opposite"> |
| <strong>front_left_wheel_link</strong><br><img src=".preview/link2.png" width="280" alt="front_left_wheel_link appearance"> | <img src=".preview/link2_default.png" width="280" alt="front_left_wheel_link collision, oblique"> | <img src=".preview/link2_default_rear.png" width="280" alt="front_left_wheel_link collision, opposite"> |
| <strong>front_right_steer_link</strong><br><img src=".preview/link3.png" width="280" alt="front_right_steer_link appearance"> | <img src=".preview/link3_default.png" width="280" alt="front_right_steer_link collision, oblique"> | <img src=".preview/link3_default_rear.png" width="280" alt="front_right_steer_link collision, opposite"> |
| <strong>front_right_wheel_link</strong><br><img src=".preview/link4.png" width="280" alt="front_right_wheel_link appearance"> | <img src=".preview/link4_default.png" width="280" alt="front_right_wheel_link collision, oblique"> | <img src=".preview/link4_default_rear.png" width="280" alt="front_right_wheel_link collision, opposite"> |
| <strong>rear_left_steer_link</strong><br><img src=".preview/link5.png" width="280" alt="rear_left_steer_link appearance"> | <img src=".preview/link5_default.png" width="280" alt="rear_left_steer_link collision, oblique"> | <img src=".preview/link5_default_rear.png" width="280" alt="rear_left_steer_link collision, opposite"> |
| <strong>rear_left_wheel_link</strong><br><img src=".preview/link6.png" width="280" alt="rear_left_wheel_link appearance"> | <img src=".preview/link6_default.png" width="280" alt="rear_left_wheel_link collision, oblique"> | <img src=".preview/link6_default_rear.png" width="280" alt="rear_left_wheel_link collision, opposite"> |
| <strong>rear_right_steer_link</strong><br><img src=".preview/link7.png" width="280" alt="rear_right_steer_link appearance"> | <img src=".preview/link7_default.png" width="280" alt="rear_right_steer_link collision, oblique"> | <img src=".preview/link7_default_rear.png" width="280" alt="rear_right_steer_link collision, opposite"> |
| <strong>rear_right_wheel_link</strong><br><img src=".preview/link8.png" width="280" alt="rear_right_wheel_link appearance"> | <img src=".preview/link8_default.png" width="280" alt="rear_right_wheel_link collision, oblique"> | <img src=".preview/link8_default_rear.png" width="280" alt="rear_right_wheel_link collision, opposite"> |
| <strong>lift_column_link</strong><br><img src=".preview/link9.png" width="280" alt="lift_column_link appearance"> | <img src=".preview/link9_default.png" width="280" alt="lift_column_link collision, oblique"> | <img src=".preview/link9_default_rear.png" width="280" alt="lift_column_link collision, opposite"> |
