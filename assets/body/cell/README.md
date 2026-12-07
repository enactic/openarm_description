# OpenArm Cell

![OpenArm Cell](https://enactic.github.io/openarm_description/components/body/cell/preview.png)

Component `body/cell`: use `type: body` and `product: cell` in a preset.
Reference points: `left_arm_mount_point`, `right_arm_mount_point`, `lifter_camera_mount_point`, `arm_origin`, `ceiling_camera_mount_point`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=body/cell`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

| Detail areas | Reference frames |
| --- | --- |
| <img src="https://enactic.github.io/openarm_description/components/body/cell/reference_frames_locator.png" width="350" alt="Detail areas in the component overview"> | <img src="https://enactic.github.io/openarm_description/components/body/cell/reference_frames.png" width="420" alt="Numbered reference frames"> |

Gold arrows show the mounting normals.

1. `left_arm_mount_point` · `+Y`
2. `right_arm_mount_point` · `-Y`
3. `lifter_camera_mount_point` · `+X`
4. `arm_origin`
5. `ceiling_camera_mount_point` · `+Z`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>base_link</strong><br><img src="https://enactic.github.io/openarm_description/components/body/cell/base_link.png" width="280" alt="base_link appearance"> | <img src="https://enactic.github.io/openarm_description/components/body/cell/base_link_default.png" width="280" alt="base_link collision, oblique"> | <img src="https://enactic.github.io/openarm_description/components/body/cell/base_link_default_rear.png" width="280" alt="base_link collision, opposite"> |
| <strong>lifter_link</strong><br><img src="https://enactic.github.io/openarm_description/components/body/cell/link1.png" width="280" alt="lifter_link appearance"> | <img src="https://enactic.github.io/openarm_description/components/body/cell/link1_default.png" width="280" alt="lifter_link collision, oblique"> | <img src="https://enactic.github.io/openarm_description/components/body/cell/link1_default_rear.png" width="280" alt="lifter_link collision, opposite"> |
