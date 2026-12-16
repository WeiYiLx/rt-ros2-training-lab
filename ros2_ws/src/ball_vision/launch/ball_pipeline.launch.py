from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, OpaqueFunction
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from pathlib import Path

import yaml


def arg(name, value_type):
    return ParameterValue(LaunchConfiguration(name), value_type=value_type)


def validate_config(path, mode):
    try:
        data = yaml.safe_load(path.read_text())
    except (OSError, yaml.YAMLError) as error:
        raise RuntimeError(f"Invalid {mode} config {path}: {error}") from error
    if not isinstance(data, dict) or "detector" not in data:
        found = list(data) if isinstance(data, dict) else type(data).__name__
        raise RuntimeError(
            f"Invalid {mode} config {path}: node name mismatch; expected top-level node "
            f"'detector' with 'ros__parameters', found {found}"
        )
    node = data["detector"]
    if not isinstance(node, dict) or not isinstance(node.get("ros__parameters"), dict):
        raise RuntimeError(
            f"Invalid {mode} config {path}: expected detector.ros__parameters mapping"
        )
    params = node["ros__parameters"]
    if mode == "competition" and "minimum_fill" not in params:
        raise RuntimeError(
            f"Invalid {mode} config {path}: missing required parameter 'minimum_fill'"
        )
    for name, value in params.items():
        if name in ("minimum_fill", "minimum_radius", "maximum_radius_fraction"):
            if type(value) is not float:
                raise RuntimeError(
                    f"Invalid {mode} config {path}: parameter '{name}' must be float, "
                    f"got {type(value).__name__} ({value!r})"
                )
        elif name in ("hsv_low", "hsv_high"):
            if (not isinstance(value, list) or len(value) != 3
                    or any(type(item) is not int for item in value)):
                raise RuntimeError(
                    f"Invalid {mode} config {path}: parameter '{name}' must be a list of "
                    f"3 integers, got {value!r}"
                )
    if "minimum_fill" in params and not 0.0 <= params["minimum_fill"] <= 1.0:
        raise RuntimeError(
            f"Invalid {mode} config {path}: parameter 'minimum_fill' must be in [0, 1]"
        )
    if "minimum_radius" in params and params["minimum_radius"] <= 0:
        raise RuntimeError(
            f"Invalid {mode} config {path}: parameter 'minimum_radius' must be positive"
        )
    if ("maximum_radius_fraction" in params
            and not 0 < params["maximum_radius_fraction"] <= 1):
        raise RuntimeError(
            f"Invalid {mode} config {path}: parameter 'maximum_radius_fraction' must be in (0, 1]"
        )
    if "hsv_low" in params and "hsv_high" in params:
        low, high = params["hsv_low"], params["hsv_high"]
        if any(not 0 <= lo <= hi <= limit
               for lo, hi, limit in zip(low, high, (179, 255, 255))):
            raise RuntimeError(f"Invalid {mode} config {path}: invalid HSV bounds")
    return params


def launch_nodes(context, *args, **kwargs):
    mode = LaunchConfiguration("mode").perform(context)
    config_arg = LaunchConfiguration("config").perform(context)
    default_config = str(Path(get_package_share_directory("ball_vision")) / "config/debug.yaml")
    if mode not in ("debug", "competition"):
        raise RuntimeError(f"Invalid mode {mode!r}: expected 'debug' or 'competition'.")
    if mode == "competition" and not config_arg:
        raise RuntimeError(
            "Competition mode requires an explicit config file: pass config:=<path>."
        )
    if config_arg:
        config_path = Path(config_arg).expanduser().resolve()
        config_origin = "explicit"
    else:
        config_path = Path(default_config)
        config_origin = "default package config"
    validate_config(config_path, mode)
    video = LaunchConfiguration("video").perform(context)
    bag = LaunchConfiguration("bag").perform(context)
    if bool(video) == bool(bag):
        raise RuntimeError("Provide exactly one input: video:=<path> or bag:=<path>.")
    trace_dir = arg("trace_dir", str)
    source = (
        Node(package="ball_vision", executable="video_source", output="screen",
             parameters=[{"video": arg("video", str), "fps": arg("fps", float),
                          "paused": arg("paused", bool), "loop": arg("loop", bool),
                          "trace_dir": trace_dir}])
        if video else
        Node(package="ball_vision", executable="bag_source", output="screen",
             parameters=[{"bag": arg("bag", str), "fps": arg("fps", float),
                          "trace_dir": trace_dir}])
    )
    return [
        LogInfo(msg=f"Mode={mode} config={config_path} ({config_origin}) validation=passed"),
        source,
        Node(package="ball_vision", executable="detector", output="screen",
             parameters=[str(config_path), {
                 "mode": mode,
                 "subscription_depth": arg("subscription_depth", int),
                 "pending_policy": arg("pending_policy", str),
                 "simulated_delay_ms": arg("simulated_delay_ms", int),
                 "trace_dir": trace_dir,
             }]),
        Node(package="ball_vision", executable="preview", output="screen",
             parameters=[{"valid_age_ms": arg("valid_age_ms", float), "trace_dir": trace_dir,
                          "use_live_age": arg("use_live_age", bool),
                          "snapshot_dir": arg("snapshot_dir", str),
                          "snapshot_input": arg("snapshot_input", bool)}]),
        Node(package="ball_vision", executable="review", output="screen",
             condition=IfCondition(LaunchConfiguration("review"))),
    ]


def generate_launch_description():
    args = {
        "video": "", "bag": "", "mode": "debug", "config": "",
        "paused": "false", "loop": "true", "fps": "30.0", "trace_dir": "",
        "subscription_depth": "10", "pending_policy": "inline", "simulated_delay_ms": "0",
        "valid_age_ms": "100.0", "use_live_age": "true",
        "snapshot_dir": "runs/snapshots",
        "snapshot_input": "false", "review": "false",
    }
    return LaunchDescription([
        *[DeclareLaunchArgument(key, default_value=value) for key, value in args.items()],
        OpaqueFunction(function=launch_nodes),
    ])
