# ZED camera mount

![ZED camera mount](.preview/preview.png)

Component `accessory/zed_mount`: use `type: accessory` and `product: zed_mount` in a preset.
Reference points: `camera_mount_point`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=accessory/zed_mount`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

<img src=".preview/reference_frames.png" width="560" alt="Numbered reference frames">

Gold arrows show the mounting normals.

1. `camera_mount_point` · `+Z`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>base_link</strong><br><img src=".preview/base_link.png" width="280" alt="base_link appearance"> | <img src=".preview/base_link_default.png" width="280" alt="base_link collision, oblique"> | <img src=".preview/base_link_default_rear.png" width="280" alt="base_link collision, opposite"> |
