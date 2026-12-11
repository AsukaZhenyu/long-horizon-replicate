# Long-Horizon Replicate 项目架构

> 更新日期：2026-12-11 · 适用仓库：`long-horizon-replicate`（`main` 分支）

## 1. 双仓库职责边界

为避免“自己的算法代码”与“外部基线/评测基础设施”互相污染，整个研究工程严格拆分为两个职责单一的仓库：

| 仓库 | 分支 | 职责 | 严禁放什么 |
| --- | --- | --- | --- |
| **[horizon-weaver](https://github.com/AsukaZhenyu/horizon-weaver)** | `v2` | 自研方法 MPU-1（`horizon_weaver/`）、自研单测/集成测试、ICML 2027 论文主稿与方法设计 | 第三方 Agent 复现、多 benchmark 重型评测装置 |
| **[long-horizon-replicate](https://github.com/AsukaZhenyu/long-horizon-replicate)**（本仓） | `main` | 第三方方法忠实复现、同预算基线实现、跨 Benchmark 统一适配器与官方判题链路、跨方法对照台账与复现报告 | 自研 `horizon_weaver` 源码与论文草稿 |

**对接方式**：评测时，将 `horizon-weaver` 作为外部可插拔的 `AgentUnderTest`（通过统一接口或外部包安装）接入本仓的 `experiments/adapters/`，与所有复现基线共享**完全一致的任务切片、沙箱宿主、预算计量与官方判题器**。

---

## 2. 目录架构

```text
long-horizon-replicate/
├── reproductions/                  # 忠实上游复现（带版本锁、环境锁、原始失败留档）
│   ├── clm/                        # Context Language Models (ContextBench kv-store)
│   ├── mage/                       # MAGE 有界复现 (MemoryArena math1)
│   ├── stateact/                   # StateAct / ReAct (ALFWorld)
│   └── tb8/                        # 历史 TB8 对照 (Terminus2 / mini-swe-agent)
├── experiments/
│   ├── adapters/                   # 核心统一评测框架（四层契约）
│   │   ├── benchmarks/             # Benchmark 适配器（TB 2.1/LHTB 2.0/CORE/MLE/MATH-500/AIME/PutnamBench，后续扩 LiveCodeBench/SWE-bench）
│   │   ├── agents/                 # 统一宿主下的基线 Agent（BaseReact/Spine/Sentry/Recuris/RRSI，后续扩 BoN/Iterative/Reflexion/Self-Discover/ToT/LATS）
│   │   ├── tests/                  # 适配器契约、非干扰保证与评分链路测试
│   │   ├── results/                # 小体积可核查的汇总结果与矩阵 JSON
│   │   └── report-sources/         # 报告生成源数据
│   ├── tb-eval/                    # Terminal-Bench 24 题分层评测装置（Pi+Spine vs Sentry）
│   └── tb-corpus/                  # TB 语料与协议配置
├── docs/
│   ├── architecture/               # 本架构文档
│   ├── plan/                       # 复现与对照实验规划（REPLICATION-EXPERIMENT-PLAN.md）
│   ├── reports/                    # 各阶段复现卡与适配报告（Word）
│   └── setup/                      # 5090 主机与推理环境配置说明
├── REPRODUCTIONS.md                # 一页总览：所有上游复现的版本锁与结论
├── README.md                       # 仓库入口与快速命令
└── AGENTS.md                       # 仓库协作规范与证据标准
```

---

## 3. 统一评测四层契约（`experiments/adapters/`）

所有横向对照（包括 `horizon-weaver` 与所有 Tier 1–3 基线）必须经过同一条四层链路，保证比较公平且可审计：

```text
BenchmarkAdapter ──▶ SandboxHost ──▶ AgentUnderTest ──▶ Grader & RunLedger
   (任务加载与切片)      (受控执行/快照)    (统一动作与预算)     (官方判题与溯源台账)
```

1. **BenchmarkAdapter（`benchmarks/`）**
   - 负责加载冻结的数据集切片（固定 commit / SHA256 / 时间戳），严格隔离公开样例（供在线反馈）与隐藏测试集（仅终局判题）。
   - 提供 `load_tasks()`、`make_host(task, config)`、`grade(task, host)` 标准接口。
2. **SandboxHost（受控宿主）**
   - 统一封装文件读写（Harness v2 fenced write action）、受限 shell/Python 执行、超时截断与状态恢复（进程沙箱或容器/Git worktree）。
   - **非干扰保证（Non-Interference）**：提交前检查与记录层不得篡改 Agent 产出物，相关不变量由 `tests/test_non_interference.py` 守护。
3. **AgentUnderTest（`agents/` + 外部 `horizon-weaver` 插件）**
   - 接收统一任务描述与预算上限（最大总 token、最大步数/轮数、单次上下文窗口上限、墙钟时间上限）。
   - 强制走统一模型客户端（OpenAI 兼容接口 / 本地 `llama.cpp`），记录每一次模型调用的真实 `prompt_tokens`、`completion_tokens`、延迟与错误码。
4. **Grader & RunLedger（判题与证据台账）**
   - 原始评分与两阶段判题分离（执行完毕冻结产物，再运行官方/独立判题器），保留 `valid` / `passed` / `detail` 三态（评分失效记为 `null`，绝不伪装成 `0`）。
   - 每轮运行产出 `run-ledger.jsonl`、`summary.json`、`matrix.json`，并记录代码 commit SHA、模型权重标识、量化参数与采样超参。

---

## 4. 证据与复现纪律（五项铁律）

任何一份复现或对照实验，只有同时满足以下五条才算完成：
1. **来源可钉**：记录上游仓库、完整 commit SHA、数据集版本与许可证（`sources.json` / `upstream.lock.json`）。
2. **环境可复现**：冻结依赖与镜像 digest（`*.lock.txt` / `protocol.json`）。
3. **路径可一键重跑**：入口脚本与完整命令写入对应 `README.md`。
4. **原始失败全保留**：`budget_wall`、超时、解析失败、judge 误判均如实入账，不做二次修饰。
5. **边界诚实声明**：明确写清与原文的差异（换模型、换量化、缩预算、换切片），不把不同模型的分数混为一谈。
