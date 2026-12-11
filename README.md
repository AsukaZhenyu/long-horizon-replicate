# Long Horizon Replicate

Horizon-Weaver 的**基线复现与统一评测仓库**（`main` 分支）。

- 自研方法（MPU-1：`horizon_weaver/`）与 ICML 2027 论文主稿位于独立仓库 **[horizon-weaver (`v2` 分支)](https://github.com/AsukaZhenyu/horizon-weaver/tree/v2)**。
- 本仓专注存放：**上游方法忠实复现**、**同预算基线实现**、**跨 Benchmark 统一适配器与官方判题链路**、以及**可追溯的实验结果与复现报告**。

## 架构与实验规划

- 仓库架构与四层评测契约：[docs/architecture/REPRODUCTION-ARCHITECTURE.md](docs/architecture/REPRODUCTION-ARCHITECTURE.md)
- 复现与三赛道对照实验规划：[docs/plan/REPLICATION-EXPERIMENT-PLAN.md](docs/plan/REPLICATION-EXPERIMENT-PLAN.md)
- 上游方法复现一页总表：[REPRODUCTIONS.md](REPRODUCTIONS.md)

## 目录结构

```text
reproductions/
  clm/              CLM 真实上下文编辑（ContextBench kv-store）
  mage/             MAGE 有界工程复现（MemoryArena math1）
  stateact/         StateAct / ReAct（ALFWorld，原生 runner）
  tb8/              历史 TB8 开发集上的 Terminus2 与 mini-swe-agent
experiments/
  adapters/         跨 Benchmark 统一宿主契约、官方判题链路与基线循环（TB 2.1/LHTB 2.0/CORE/MLE/MATH-500/AIME/PutnamBench）
  tb-eval/          Terminal-Bench 24 题分层评测装置（Pi+Spine 插件 vs Sentry 核心）
  tb-corpus/        Terminal-Bench 语料与协议清单
docs/
  architecture/     双仓边界与四层评测架构说明
  plan/             复现与三赛道对照实验规划
  reports/          各阶段复现卡与适配实验报告（Word）
  setup/            5090 主机与推理环境说明（Word）
```

## 证据标准

复现的核心产出不是单个分数，而是**完整可复查的执行路径 + 原始记录 + 边界说明**。一份复现或对照实验算完成，必须同时回答：

| # | 问题 | 落在哪里 |
| --- | --- | --- |
| 1 | 复现的是谁、哪个版本 | 上游仓库 + 完整 commit SHA + 许可证，`sources.json` / `upstream.lock.json` |
| 2 | 环境到底是什么 | 解析后的依赖锁（`*.lock.txt`、`linux-wheels.lock.json`、`data-manifest.json`） |
| 3 | 怎么跑出来的 | 各自 `README.md` 命令序列 + `run.py` / `launch.py` 入口 |
| 4 | 跑出了什么 | `reports/` 或 `results/` 中的 JSON / 表格，**失败轨迹同样保留** |
| 5 | 该怎么信它 | 报告写清与原文差异（换模型、换量化、缩预算），以及哪些结论不成立 |

原始大文件（上游 clone、venv、模型权重、原始日志、容器缓存）一律不入库，留在被 `.gitignore` 忽略的 `_work/`、`.cache/` 或 `.horizon/` 中；小体积、可核查的判定与汇总文件入库。

## 适配器测试入口

```bash
# 运行统一适配器单元测试（需将 experiments/adapters 加入 PYTHONPATH）
PYTHONPATH=experiments/adapters python -m pytest experiments/adapters/tests -q
```

## 分支与标签约定

长期以 `main` 为主分支，确保跨方法对照表在同一提交上可读；历史复现归档标签与从 `horizon-weaver` 迁入的来源记录保持不变：

| 目录 | 来源分支 | 来源提交 |
| --- | --- | --- |
| `reproductions/clm/` | `codex/repro-clm` | `e4bb7fa5e48690cc024d27b9a041f4bf5111d355` |
| `reproductions/mage/` | `codex/repro-mage` | `0df3efdfb84e6645d696199f99f96717b44bb67e` |
| `reproductions/stateact/` | `codex/repro-stateact` | `548c4ecd6a1b54da14c76f68f0fbf75830ae3f05` |
| `reproductions/tb8/` | `codex/repro-tb8` | `82aea933227a524b00d5029b9962cc00251b69b7` |
| `experiments/tb-eval/` | `codex/tb-eval-harness` | `7a5c305fec437c026603efb8a8b81a88016d7c4c` |

## 本机忽略目录

| 目录 | 内容 |
| --- | --- |
| `_work/` | 上游 clone、虚拟环境、原始日志、镜像上下文及历史本地归档 |
| `.horizon/` | 按方法隔离的数据与 venv |
| `.cache/` | Benchmark 检出、本地模型权重（如 `qwen3.5-9b-q4_k_m.gguf`）与逐题缓存 |
