# Long-Horizon Replicate 仓库协作约定

## 仓库定位 · 2026-12-11

本仓（`long-horizon-replicate`）是 **Horizon-Weaver（ICML 2027）的基线复现与统一评测仓库**，与自研方法主仓严格分工：

- **自研方法主仓**：`https://github.com/AsukaZhenyu/horizon-weaver`（`v2` 分支），存放 `horizon_weaver/` 核心实现、自研回归测试及论文主稿。
- **本仓职责**：存放上游方法忠实复现（`reproductions/`）、统一跨 Benchmark 适配器与官方判题链路（`experiments/adapters/`、`experiments/tb-eval/`）、同预算基线实现（Tier 1：`Direct` / `Best-of-N` / `Iterative Repair` / `ReAct`；Tier 2：`Reflexion` / `Self-Discover` / `BoT` / `ToT` / `LATS`）及全部复现报告。

## 核心架构与规划入口

- 架构契约：[docs/architecture/REPRODUCTION-ARCHITECTURE.md](docs/architecture/REPRODUCTION-ARCHITECTURE.md)
- 实验规划：[docs/plan/REPLICATION-EXPERIMENT-PLAN.md](docs/plan/REPLICATION-EXPERIMENT-PLAN.md)
- 复现总表：[REPRODUCTIONS.md](REPRODUCTIONS.md)

## 开发与评测纪律

1. **不要把自研 `horizon_weaver` 源码直接写回本仓**：评测自研方法时，通过 `experiments/adapters/agents/` 的外部桥接器调用独立安装的 `horizon-weaver` 包，并记录其 commit SHA。
2. **所有对比必须走同一套宿主与判题器**：基线与自研方法共享相同的冻结题单、总 token / 验证预算上限、超时配置与两阶段官方判题器。
3. **如实保留失败与无效评分**：超时、`budget_wall`、解析失败、judge 误判均写入 `run-ledger.jsonl` 与报告；评分失效记为 `null`，不伪装成 `0`。
4. **大文件严禁入库**：模型权重、上游 git clone、venv 与容器镜像上下文一律留在 `.cache/`、`_work/` 或 `.horizon/`。
5. **分支规范**：长期维护 `main` 分支，确保所有基线与对照矩阵在同一棵提交树上可读。
