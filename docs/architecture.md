# 架构设计文档

## 多 Agent 协作模式

本项目采用 **Orchestrator + Sub-Agents** 模式：

- **Orchestrator**：主控 Agent，负责任务分发与结果汇总，进行长链推理后输出最终决策
- **Sub-Agents**：三个专业领域 Agent 独立运行，各自聚焦单一维度，降低推理负载、提高专业深度

## 为什么用多 Agent 而非单 Agent？

| 对比项 | 单 Agent | 多 Agent |
|---|---|---|
| 安全分析深度 | 一般 | 专注，覆盖更全面 |
| 性能分析准确率 | 一般 | 高，专业知识集中 |
| 可扩展性 | 差 | 好，可独立添加新 Agent |
| Token 消耗 | 单次大 | 分散，每个 Agent 上下文更干净 |

## Token 消耗估算

每次完整审查约消耗：
- SecurityAgent: ~800 tokens
- QualityAgent: ~800 tokens  
- PerformanceAgent: ~800 tokens
- Orchestrator: ~1500 tokens
- **合计: ~3900 tokens / 次**

按日均 1000 次审查：约 390 万 tokens/天
