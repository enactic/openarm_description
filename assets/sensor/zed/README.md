# ZED camera

Component `sensor/zed`: use `type: sensor` and `product: zed` in a preset.
The model comes from the `zed_description` package; pass `camera_model` (and optionally `camera_name`) in the preset `config`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=sensor/zed`. The file formats are described in [Components](../../../docs/components.md).
