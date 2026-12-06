# Compatibility with earlier versions

The presets moved from `assets/robot/openarm_v*/config/robot_presets/` to `presets/v1/` and `presets/v2/`. The previous preset directories are symbolic links to the new ones. The V1/V2 Xacro entry points remain at their previous paths.

Arm assets now live under `assets/arm/openarm_v*/`, with YAML files directly in `config/` and meshes in `meshes/`. In custom presets, replace arm components using `type: robot` and `config: arm` with `type: arm` and `config: null`; update any direct references to the old arm asset paths.

If a symlink build fails because an existing install contains real `robot_presets` directories where symlinks are now expected, remove this package's build and install directories and build again:

```bash
cd ~/ros2_ws
rm -rf build/openarm_description install/openarm_description
colcon build --packages-select openarm_description --symlink-install
source install/setup.bash
```

## Collision groups

Components can keep inline collision entries in `config/link/collisions.yaml`. To migrate one, move the entry or list unchanged under its link key and a set name in `config/link/collision_sets.yaml`. Replace the old entry with that set name. Presets continue selecting the same component-level group with `collisions`. See the [V2 arm’s groups](../assets/arm/openarm_v2.0/config/link/collisions.yaml) and [per-link sets](../assets/arm/openarm_v2.0/config/link/collision_sets.yaml).

## Single-arm presets

To preview a bare arm, use `component:=arm/openarm_v1.0` or `component:=arm/openarm_v2.0` with the display launch or the [single-component Xacro entry](usage.md#single-components). These replace the `v1/left_arm`, `v1/right_arm`, `v2/left_arm` and `v2/right_arm` preview presets. The standalone model uses the component's native joint names and handedness. Use a custom preset for a mirrored bare arm, side-specific names or a control system.

For the V1 right arm with the parallel gripper, use `v1/default_single` in place of `v1/right_arm_with_parallel_link`. Downstream configurations should use the `openarm_` prefix, the `openarm_hardware_interface` system and the `can_interface` argument for this preset.
