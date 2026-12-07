# ZED camera

![ZED camera](https://enactic.github.io/openarm_description/components/sensor/zed/preview.png)

Component `sensor/zed`: use `type: sensor` and `product: zed` in a preset.
The model comes from the `zed_description` package; pass `camera_model` (and optionally `camera_name`) in the preset `config`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=sensor/zed`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

<img src="https://enactic.github.io/openarm_description/components/sensor/zed/reference_frames.png" width="560" alt="Numbered reference frames">

1. `zed_left_camera_frame_optical`
2. `zed_right_camera_frame_optical`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>zed_camera_center</strong><br><img src="https://enactic.github.io/openarm_description/components/sensor/zed/zed_camera_center.png" width="280" alt="zed_camera_center appearance"> | <code>zedm.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/sensor/zed/zed_camera_center_default.png" width="280" alt="zed_camera_center zedm.stl collision, oblique"> | <code>zedm.stl</code> (default)<br><img src="https://enactic.github.io/openarm_description/components/sensor/zed/zed_camera_center_default_rear.png" width="280" alt="zed_camera_center zedm.stl collision, opposite"> |
