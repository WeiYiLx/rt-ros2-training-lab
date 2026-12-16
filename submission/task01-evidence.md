# 任务一提交摘要

完整报告与证据：`runs/task01/REPORT.md`

- 视频模式启动：`ros2 launch ball_vision ball_pipeline.launch.py video:="$PWD/assets/clip_a.mp4"`
- 回放模式启动：先 `ros2 bag record -s mcap -o runs/replay_results /ball/detection`，再
  `ros2 launch ball_vision ball_pipeline.launch.py bag:="$PWD/assets/reference_bag" use_live_age:=false`
- 原图发布者：视频模式为 `video_source`，回放模式为 `bag_source`；两者都只以单发布者向 `/camera/image_raw` 发布，检测节点统一为 `detector`，发布 `/ball/detection`。
- 第 80 帧：球可见，1 个检测框（中心 `(108, 82)`，尺寸 `60×60`）。
- 第 94 帧：球完全出画，`/ball/detection` 消息存在且 `detections: []`（时间戳 `1700000003133333333` ns，`camera_optical_frame`）。
- 第 104 帧：球重新入画，1 个检测框（中心 `(47, 111)`，尺寸 `70×70`）。
- 回放配对（按 header 时间戳）：配对 116 帧，未配对 0 帧，空/非空不一致 0，最大框差异 0 px。
- 证据目录：`runs/task01/video/`、`runs/task01/replay/`（含截图、检测消息日志、节点话题图、录包与配对报告）。
