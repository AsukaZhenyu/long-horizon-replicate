# Horizon-Weaver 复现与对照实验规划

> 更新日期：2026-12-11 · 配套架构见 [REPRODUCTION-ARCHITECTURE.md](../architecture/REPRODUCTION-ARCHITECTURE.md)

## 1. 实验总目标

本仓承担 **ICML 2027（MPU-1 = H01 + H02）** 所需的全部**外部基线复现、同预算对照实验与主流 Benchmark 评测**，核心回答三个问题：

1. **vs 简单暴力缩放**：在完全相同的冻结 SLM、总 token 与验证预算下，Horizon-Weaver 是否稳定优于 `Direct`、`Best-of-N` 与 `Linear Iterative Repair`？
2. **vs 主流探索/推理基线**：在统一宿主与等预算约束下，Horizon-Weaver 相比 `ReAct`、`Reflexion`、`Self-Discover`、`Buffer of Thoughts`、`ToT / LATS`（以及已有上下文/长程复现基线）在完成率、探索效率与误剪率上是否具有显著优势？
3. **vs 前沿闭源模型上限**：在主流客观验证基准上，冻结 9B/14B SLM 经由 Horizon-Weaver 探索后，能将能力上限推到哪一代前沿闭源模型的公开榜单水平？

---

## 2. Benchmark 赛道规划（快慢分层，先快后重）

所有赛道均遵循 **Fast-Dev（30 题分层极速子集，小时级迭代）→ Frozen-Eval（官方全量或冻结时间切片，论文主表）** 的两级推进策略：

| 赛道 | 优先级 | Benchmark | 验证机制 | Fast-Dev 切片 | 论文主表切片 | 当前接入状态 |
| --- | --- | --- | --- | --- | --- | --- |
| **Track 1** | **P0（最快）** | **LiveCodeBench**（Code Generation） | 纯 Python 沙箱 + 公开/隐藏测试 | 30 题（Easy/Medium/Hard 各 10 题） | 最近 6 个月防污染时间切片（~150–200 题） | 待接入 `benchmarks/livecodebench.py` |
| **Track 2A** | **P0（快）** | **AIME 2024 + AIME 2025** | Python 辅助探索 + 精确整数判分 | AIME 2024（30 题） | AIME 2024+2025 全量（60 题） | 已有 `benchmarks/content.py` 非正式数学路径，需锁定 2024/2025 切片 |
| **Track 2B** | **P1（形式化）** | **PutnamBench**（Lean 4） | Lean 4 编译器形式化验证 | 30 题可快速编译子集 | 冻结正式子集（5090/Linux） | 已有 `benchmarks/formal_math.py` |
| **Track 3** | **P1（工程权威）** | **SWE-bench Verified** | `git worktree` + Docker `pytest` | 30 题短耗时精选子集（Verified-Mini） | 100 题分层 → 500 题全量 | 待接入 `benchmarks/swebench.py` |
| **Track 4** | **P2（已有存量）** | **Terminal-Bench 2.1 / LHTB 2.0 / CORE-Bench / MLE-bench** | 官方容器与两阶段判题器 | 已有 smoke 与 24 题分层集 | 按需作为长程终端/科研补充表 | 已接入 `experiments/adapters/benchmarks/` |

---

## 3. 三层基线复现矩阵

为避免在无关框架上陷入无底洞，基线按**科研必要性与工程投入产出比**分为三层：

### Tier 1：同 SLM 零依赖核心基线（**所有赛道必跑**）
直接实现在 `experiments/adapters/agents/` 中，作为每条赛道的硬底线：
- **B0 — Direct (`pass@1`)**：单次零反思生成，标定冻结 SLM 下界。
- **B1 — Best-of-N (`BoN`)**：同总 token / 同验证次数预算的独立多采样，按公开测试/验证器选优。
- **B2 — Linear Iterative Repair**：同预算的线性“执行 → 看报错 → 修改”循环（无方法空间、无分支图）。
- **B3 — Base ReAct**：已有 `agents/base_react.py`，作为标准工具交互基线。

### Tier 2：ICML 2027 论文必对标的探索/推理基线（**Track 1 & 2 必跑，Track 3 精选**）
统一接入 `experiments/adapters/agents/`，使用完全相同的模型客户端、预算上限与判题器，避免“各自一套脚本导致口径不一致”：
- **Reflexion**：跨尝试文本自我反思记忆（对照 Horizon-Weaver 的结构化认知图与反例锚点）。
- **Self-Discover**：先从推理模块组合出任务特定结构再求解（对照 H01 的执行反馈驱动动态方法特化）。
- **Buffer of Thoughts (BoT)**：检索并实例化高层思维模板（对照 H01 带类型模板 + 跨快照差分）。
- **ToT / LATS**：树搜索 + 估值/反馈回溯（对照 H02 的共享权重条件视图 + 联合信息增益批次导航）。

### Tier 3：上游忠实复现归档 + 前沿闭源模型公开榜单参照
- **已有上游忠实复现（冻结归档，按需复跑）**：`reproductions/` 中的 `CLM`、`MAGE`、`StateAct`、`TB8`，以及 `experiments/adapters/agents/` 中已接入的 `Spine`、`Sentry`、`Recuris`、`RRSI`。
- **前沿闭源模型参照（零 API 成本）**：直接引用 LiveCodeBench、AIME 2024/2025、SWE-bench Verified 官方排行榜的公开 `pass@1`（记录模型快照、发布日期与评测口径），用于标定 `SLM + Horizon-Weaver` 的上限水位。

---

## 4. 统一预算与公平性协议

1. **预算对齐维度**：同一赛道内，所有方法（Tier 1 / Tier 2 / `horizon-weaver`）严格对齐：
   - 同一冻结 SLM（主测 `Qwen3.5-9B Q4_K_M`，扩测 `Qwen2.5-14B` / `5090 fp16`）
   - 同一总生成 token 上限（如每题 24k / 48k / 96k tokens 档位，绘制 Token–Accuracy 缩放曲线）
   - 同一沙箱/验证器调用上限与单次调用超时
   - 同一公开样例与隐藏测试集划分
2. **输出台账格式**：每次评测统一写入 `experiments/adapters/results/<track>-<exp-id>/`：
   - `protocol.json`（冻结的题单 SHA256、模型参数、预算上限、代码 commit）
   - `run-ledger.jsonl`（逐题逐轮的 token、时延、沙箱次数、通过状态）
   - `matrix.json` & `summary.json`（跨方法汇总表，含均值、中位数与失败分类）

---

## 5. 分阶段执行路线图

### Phase 0：收口与基线脚手架（第 1 周前半）
- 在 `experiments/adapters/agents/` 中补齐 Tier 1 基线：`direct.py`、`best_of_n.py`、`iterative_repair.py` 与外部 `horizon_weaver_adapter.py` 桥接器。
- 接入 `benchmarks/livecodebench.py`（先锁 30 题 Fast-Dev 切片）与锁定 `AIME 2024/2025`（60 题）数据清单。

### Phase 1：Track 1 & 2 首轮硬对照（第 1 周后半 – 第 2 周初）
- 在 **LiveCodeBench 30 题** 与 **AIME 2024 30 题** 上跑通 `Direct / BoN / Iterative / ReAct / Horizon-Weaver` 五组同预算对照。
- 输出第一张 **Token–Accuracy 缩放曲线**（叠加上前沿闭源模型公开榜单水平线），定位 `horizon-weaver` 相比 `BoN` 与 `Iterative` 的真实差距并反馈给 `horizon-weaver` 仓库迭代。

### Phase 2：补齐 Tier 2 主流基线 + 接入 Track 3（第 2 周 – 第 3 周）
- 在 `experiments/adapters/agents/` 实现并测试 `Reflexion`、`Self-Discover`、`BoT`、`ToT/LATS`，在 Track 1 & 2 冻结切片上完成全量对比。
- 接入 `benchmarks/swebench.py`（30 题 Verified-Mini），完成 `Direct / BoN / Iterative / ReAct / Horizon-Weaver` 首轮软件工程对照，并补跑 PutnamBench 30 题形式化子集。

### Phase 3：全量冻结评测与论文主表生成（第 4 周）
- 在所有冻结测试集上以固定代码 commit 跑完主表与多 seed 稳定性验证，自动导出 `matrix.json` 与 `docs/reports/` 实验报告，供 `horizon-weaver` 仓库的 ICML 2027 主稿直接引用。
