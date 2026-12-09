# EmbeddedGym 工作约定

- 评测任务放在 `tasks/<id>/`。每个 Harbor 任务自行声明容器环境、提交产物、裁判和 Oracle，能脱离 Web UI 运行。
- 修改裁判或评分规则后，使用 Harbor 的 Oracle 和 NOP 核验正负样本；不得把参考解或隐藏输入放入 Agent 镜像。
- Web UI 从 Harbor 的 `jobs/` 读取评测产物。新增任务的通用结果应直接显示，任务专属指标由裁判输出。
- 当前 Codex 会话直接完成分析、实现和验证。除非用户授权运行实际模型评测，只使用无需模型调用的 Oracle、NOP 和本地测试。
