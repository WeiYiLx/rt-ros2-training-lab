# 任务三提交摘要

完整报告与证据：`runs/task03/REPORT.md`

- 新增 `/preview/save_snapshot`（`std_srvs/srv/Trigger`）服务到 `preview` 节点，默认保存到 `runs/snapshots/`。
- 无图像时调用：`success=False`，`message='No annotated image available yet; snapshot not saved'`，预览日志记录 `Snapshot rejected`。
- 收到带检测框标注图后调用：`success=True`，`message='Saved snapshot to /home/weiyi/BIG 3/rt-ros2-training-lab/runs/snapshots/snapshot_1797436612426008203.png'`，保存 PNG 416×300 且画面含绿色检测圆框（852 个绿色像素）。
- 完整复查（`--start-frame 75 --frame-count 30`）：Feedback 10/2、20/2、30/6；最终 `Status: SUCCEEDED`，`frames=30; detections=6`。
- 取消复查（`--start-frame 15 --frame-count 90 --cancel-after 0.5`）：Feedback 10/0、20/0；`Cancellation acknowledged`；最终 `Status: CANCELED`，`frames=24; detections=0`（部分统计）。
- 一句话：快照用服务是因为需要单次同步返回成功/失败与文件路径；录像复查用动作是因为需要持续进度反馈、可取消并返回最终统计。
- 证据目录：`runs/task03/`；标注图：`runs/snapshots/snapshot_1797436612426008203.png`。
