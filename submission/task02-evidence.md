# 任务二提交摘要

完整报告与证据：`runs/task02/REPORT.md`

- 模式入口：`mode:=debug`（默认）/ `mode:=competition`，`config:=<yaml>` 指定配置。
- 错误配置拦截：
  - `wrong_node.yaml`：`node name mismatch; expected top-level node 'detector' ... found ['old_detector']`，退出码 1，未启动节点。
  - `wrong_type.yaml`：`parameter 'minimum_fill' must be float, got int (1)`，退出码 1，未启动节点。
- 比赛模式合法配置 `explicit_default.yaml`：校验通过并启动，`minimum_fill=0.58`，第 80 帧检出 1 个框（中心 `(108, 82)`，尺寸 `60×60`）。
- 调试模式未传 `config`：使用包内 `config/debug.yaml` 默认值，实际生效 `minimum_fill=0.58`。
- 运行中改参：`ros2 param set /detector minimum_fill 1.0` 成功；第 80 帧从 1 个框变为 `detections: []`（`source.csv` 帧 80 时间戳对应 `preview.csv` 记录由 1 变 0）。
- 何时要求显式配置：比赛模式必须显式传 `config` 并通过节点名/浮点类型/范围校验；调试模式允许省略 `config` 使用默认值，且可用 `ros2 param set` 运行时调参。
- 证据目录：`runs/task02/`（日志、配置副本、参数查询输出、截图、配对 lookup 与检测消息录制）。
