# OpenArm V1.0 arm

![OpenArm V1.0 arm](.preview/preview.png)

Component `arm/openarm_v1.0`: use `type: arm` and `product: openarm_v1.0` in a preset.
Reference points: `ee_mount_point`.

Preview it with `ros2 launch openarm_description display_openarm.launch.py component:=arm/openarm_v1.0`. The file formats are described in [Components](../../../docs/components.md).

## Reference frames

| Detail areas | Reference frames |
| --- | --- |
| <img src=".preview/reference_frames_locator.png" width="350" alt="Detail areas in the component overview"> | <img src=".preview/reference_frames.png" width="420" alt="Numbered reference frames"> |

Gold arrows show the mounting normals.

1. `ee_mount_point` · `+Y`

## Link previews

| Appearance | Collision · oblique | Collision · opposite |
| --- | --- | --- |
| <strong>link0</strong><br><img src=".preview/base_link.png" width="280" alt="link0 appearance"> | <img src=".preview/base_link_default.png" width="280" alt="link0 collision, oblique"> | <img src=".preview/base_link_default_rear.png" width="280" alt="link0 collision, opposite"> |
| <strong>link1</strong><br><img src=".preview/link1.png" width="280" alt="link1 appearance"> | <img src=".preview/link1_default.png" width="280" alt="link1 collision, oblique"> | <img src=".preview/link1_default_rear.png" width="280" alt="link1 collision, opposite"> |
| <strong>link2</strong><br><img src=".preview/link2.png" width="280" alt="link2 appearance"> | <img src=".preview/link2_default.png" width="280" alt="link2 collision, oblique"> | <img src=".preview/link2_default_rear.png" width="280" alt="link2 collision, opposite"> |
| <strong>link3</strong><br><img src=".preview/link3.png" width="280" alt="link3 appearance"> | <img src=".preview/link3_default.png" width="280" alt="link3 collision, oblique"> | <img src=".preview/link3_default_rear.png" width="280" alt="link3 collision, opposite"> |
| <strong>link4</strong><br><img src=".preview/link4.png" width="280" alt="link4 appearance"> | <img src=".preview/link4_default.png" width="280" alt="link4 collision, oblique"> | <img src=".preview/link4_default_rear.png" width="280" alt="link4 collision, opposite"> |
| <strong>link5</strong><br><img src=".preview/link5.png" width="280" alt="link5 appearance"> | <img src=".preview/link5_default.png" width="280" alt="link5 collision, oblique"> | <img src=".preview/link5_default_rear.png" width="280" alt="link5 collision, opposite"> |
| <strong>link6</strong><br><img src=".preview/link6.png" width="280" alt="link6 appearance"> | <img src=".preview/link6_default.png" width="280" alt="link6 collision, oblique"> | <img src=".preview/link6_default_rear.png" width="280" alt="link6 collision, opposite"> |
