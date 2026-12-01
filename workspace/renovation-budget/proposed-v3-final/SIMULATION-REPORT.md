# Box 模拟报告（2026-11-17，Asia/Shanghai）

未调用 Mac。在临时库中用快照重建 19 篇（预算变化用长于 19995 字的占位补全，模拟「备份实况完整原文」）。

结果：全部通过。

- 非 Tony `--vault`：拒绝（exit 2）
- `--dry-run`（默认）：校验通过，19 篇计划写入，未改文件
- 写入前 mtime/hash 变化：中止（exit 5），未写
- 写入中途失败：整批从完整原文备份恢复（exit 7）
- `--apply`：19 篇原子写入成功；18 篇与 preview 一致；预算变化仅页眉/首行补丁且备份为补全后的完整原文、结果未缩短
- 再次 `--apply`：19 篇 ALREADY APPLIED，written=0，内容未变

验证脚本：`/workspace/renovation-budget/proposed-v3-final/box_simulate.py`
