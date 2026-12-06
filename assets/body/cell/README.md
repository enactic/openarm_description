# OpenArm Cell

![OpenArm Cell](.preview/preview.png)

Component `body/cell`: use `type: body` and `product: cell` in a preset.
Reference points: `left_arm_mount_point`, `right_arm_mount_point`, `lifter_camera_mount_point`, `arm_origin`, `ceiling_camera_mount_point`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=body/cell`. The file formats are described in [Components](../../../docs/components.md).

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>base_link</strong><br><img src=".preview/base_link.png" width="280" alt="base_link appearance"> | <img src=".preview/base_link_default.png" width="280" alt="base_link collision, oblique"> | <img src=".preview/base_link_default_rear.png" width="280" alt="base_link collision, opposite"> |
| <strong>lifter_link</strong><br><img src=".preview/link1.png" width="280" alt="lifter_link appearance"> | <img src=".preview/link1_default.png" width="280" alt="lifter_link collision, oblique"> | <img src=".preview/link1_default_rear.png" width="280" alt="lifter_link collision, opposite"> |
