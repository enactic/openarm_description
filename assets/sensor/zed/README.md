# ZED camera

![ZED camera](.preview/preview.png)

Component `sensor/zed`: use `type: sensor` and `product: zed` in a preset.
The model comes from the `zed_description` package; pass `camera_model` (and optionally `camera_name`) in the preset `config`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=sensor/zed`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

<img src=".preview/reference_frames.png" width="560" alt="Numbered reference frames">

1. `zed_left_camera_frame_optical`
2. `zed_right_camera_frame_optical`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>zed_camera_center</strong><br><img src=".preview/zed_camera_center.png" width="280" alt="zed_camera_center appearance"> | <img src=".preview/zed_camera_center_default.png" width="280" alt="zed_camera_center collision, oblique"> | <img src=".preview/zed_camera_center_default_rear.png" width="280" alt="zed_camera_center collision, opposite"> |
