# jcheng-benchmark

**简体中文** | [English](README.md)

JCHENG Robotics 生态的离线、只读基准测试工具。它声明基准套件，读取由能力仓或系统仓导出的录制 JSONL 数据集，计算预先注册的指标并生成带来源标注的报告。工具本身不加入 DDS、不打开设备、不读取传感器、不发送运动命令。唯一实时路径是 [`tools/live/`](tools/live/README.md) 下隔离的、仅由操作者运行的 host/DDS 探针；它不被安装、不被工具导入，产出原始快照而不是基准报告。

> 状态：**实验性**，截至 2026-12-17。版本 0.2.0 release candidate。CI 仅使用
> Python 3.12，对应 Jazzy/Ubuntu 24.04 工具链（2026-11-28）。仓库收录 SGC 回放报告，源数据集存放在仓库之外。`m2-action-error-v2` 已预注册但尚未运行，`jcr-mmr-002-action-error-v1` 已提案
> 但无阈值；工具只用合成数据自测，因此不作出精度、时延或硬件方面的结论。2026-12-05
> 起物理单位（`rad`/`m`）指标必须声明匹配的 `source_unit`：缺失或不一致会在加载时
> 拒绝，报告会回显该字段；冻结的 `m2-action-error-v2` 以 `legacy_mixed` 加载但在运行
> 时被拒绝（未解决的指标债务）。JCR-MMR-002 套件已声明 rad 的 `source_unit`。仓库随探针
> 迁移了一份 2026-11-17 的只读 host/DDS 快照，它不是套件结果。
> 本文为英文主文档的中文对照；如有歧义，以英文版为准。

## 固定单元搬运草稿套件（2026-12-17）

[`fixed-cell-transfer-v1`](benchmarks/suites/fixed-cell-transfer-v1.yaml)（[#30](https://github.com/JCHENG-Robotics/jcheng-benchmark/pull/30)，2026-12-17）是面向 SCEN-01 固定单元单件搬运与入座任务的**草稿** L3/mock 套件。它附带离线正例与反例夹具，覆盖入座成功（`formal_mock.jsonl`：9/10 次试验 → 0.9）、仅接触边缘、释放后滑移、重复试验、缺少侧视图、历史数据混入、签署前修改阈值与安全中止。这里只做离线分类与计数：不执行运动、不接触硬件，也未评测独立的入座见证。声明的 `safety_abort_rate <= 0.0` 与 `task_success_rate >= 0.9` 是提议默认值，须在正式批次（E09）前由所有者和独立 QA 冻结；不适用任何正式阈值或硬件结果。

## 已运行的基准套件（2026-12-08，2026-12-10 同步）

套件均先于数据声明，并各自保留级别、数据集与阈值。以下没有任何硬件结果。

- **接触与抓取（L2，MuJoCo，实测托盘/槽口夹具）。** [`dtc-crm-contact-v1`](benchmarks/suites/dtc-crm-contact-v1.yaml) 约束任务：接触 ≥1 对、抬升 ≥0.03 m、保持滑移 ≤1.0 mm（contract），以及运输 ≤0.4 mm、入座误差 ≤0.8 mm、入槽成功率 ≥0.9（performance）。2026-12-08 声明的基线未通过：运输 7.12 mm、入座误差 2.45 mm、入槽 0.0。[`gsh-grasp-stability-v1`](benchmarks/suites/gsh-grasp-stability-v1.yaml) 约束物体与夹爪关系，共三层九个阈值（contract：抬升 ≥100 mm、保持滑移 ≤0.5 mm、旋转漂移 ≤1.0°、运输 ≤5.0 mm；performance：运输 ≤1.0 mm 与 ≤0.4 mm、物体漂移 ≤0.5 mm、抓取成功率 ≥0.9）。冻结的 DTC-CRM 基线仅通过 contract（4.97 mm，level A）；轨迹整形后的 GSH 配置在同一引擎与夹具上实测 0.03–0.25 mm（level D），但尚未被接受为新基准，套件未因此重设阈值。[`ocm-c4-transport-v1`](benchmarks/suites/ocm-c4-transport-v1.yaml) 已声明，尚无报告。
- **KIC 运动学套件。** 六个套件在各自范围内全部通过：`kic-kinematic-consistency-v1`（L1 mock，5,344 样本，0.1 mm / 0.1 mrad）、`kic-historical-reconstruction-v1`（L4 录制，20 集，K1 0.1 mm / 0.1 mrad）、`kic-calibration-behavior-v1`（L1 mock，6 例）、`kic-historical-lineage-v1`（L4 录制，94 帧，未匹配 0）、`kic-image-lineage-v1`（L4 录制，586 次丢弃，归因率 1.0，最大时间压缩 0.933 s）、`kic-calibration-validation-v1`（L1 mock，7 项检查）。历史重建只到 K1；K2/K3 仍 BLOCKED。
- **回放一致性。** `skill-replay-agreement-v1` 及其按试验分组变体在 3 个试验组的 8 个可比 Generation-1 样本上运行：分类一致 8/8，但两个套件都未注册阈值，结果为 **inconclusive**。它衡量回放一致性，不是任务成功率。
- **OCU v2 协议。** `ocu-simulation-cell-v1`（L1）及其 mock 变体均 10/10 通过，放置 p95 8.89 mm；`ocu-application-task-v1`（L3 mock）10/10 通过；故障矩阵按设计为 inconclusive（成功率 0.1538，注入 11 个故障）；L2 Gazebo 单元与 L3 回放套件的安全与契约门禁全部通过，但因未声明性能阈值，协议结果为 inconclusive。跨级报告保持 L0–L5 结果不可比较。

## 场景与技能回放证据（2026-12-07）

[SGC 录制数据回放复跑](evidence/benchmark_20261206_sgc_e2e_r2/report.md)在单次试验的四个样本上通过分类保留门限，结果仅覆盖回放链路。

## 范围与边界

| 项 | 本仓库 |
|---|---|
| 层 | BENCH — 不在运行时依赖图中（见 [`.github` `docs/repo-taxonomy.md`](https://github.com/JCHENG-Robotics/.github/blob/main/docs/repo-taxonomy.md)） |
| 输入 | 套件 YAML 声明、录制 JSONL 数据集、命令行来源字段 |
| 输出 | JSON 基准报告与 Markdown 渲染 |
| 硬件访问 | 工具为 `none`（`capability.yaml`）；隔离的 `tools/live/` 探针读取主机计数器并以只读方式订阅实时图 |
| 拥有设备 | 无 |
| 运动权限 | `none`；`control_path: none` |
| 禁止 | 工具加入 DDS/ROS、打开设备、发送运动命令、修改测量数据、把合成结果表述为硬件结果 |

本仓库**不是**运行时能力。没有产品仓导入它，它不在 `ecosystem.lock.yaml` 中，也没有通往机器人的路径。它是测量工具：文件进，报告出。

## 为什么存在

过去基准数字由各仓自行产生，样本格式、聚合规则和来源说明各不相同，导致横向比较脆弱，合成运行也容易滑向硬件结论。

本仓库固定三件事：

1. **先声明套件，再采集数据。** 指标、最小样本数和门限先写清楚，然后才采集数据。
2. **数据用哈希标识，不复制进仓。** 每份报告记录数据集 SHA-256、套件 SHA-256、操作者、主机和时间；大体积录制留在仓外。
3. **结果按层级和数据来源标注。** 合成或 mock 运行永远不是硬件结果，基准通过也永远不是安全认证。

完整规则见 [docs/BENCHMARK_PROTOCOL.md](docs/BENCHMARK_PROTOCOL.md)。

## 测量内容

| 指标类型 | 每个样本的输入 | 输出 |
|---|---|---|
| `position_error` | `measured_m` 与 `reference_m`，均为米制 `[x, y, z]` | 逐样本欧氏误差（毫米），再计算 mean/p50/p95/max/min |
| `scalar` | 一个有限数值字段，例如 `latency_ms` | 按声明单位计算 mean/p50/p95/max/min |
| `success_rate` | 一个布尔字段，默认 `success` | 真值计数除以样本数 |

百分位采用最近秩定义，不依赖插值库。任何一行格式错误都会中止运行，不会静默丢弃。

## 仓库结构

```text
jcheng-benchmark/
├── capability.yaml          # 准入清单：BENCH 层、无硬件访问
├── benchmarks/
│   ├── README.md            # 套件目录与编写说明
│   └── suites/              # 预先注册的套件声明（模板）
├── docs/
│   ├── ARCHITECTURE.md      # 信任边界与组件
│   ├── BENCHMARK_PROTOCOL.md# 预注册、层级、格式、结果规则
│   ├── EVIDENCE.md          # 报告存储与不可变性
│   └── HOST_BENCHMARK.md    # 迁移的 host/DDS 探针与 2026-11-17 结果
├── evidence/                # 报告，以及迁移的 2026-11-17 快照
├── src/jcheng_benchmark/    # 无 ROS 依赖的 runner、模型、统计、CLI
├── scripts/check_repo_gate.sh
├── tests/                   # 单元、CLI、报告与边界测试
└── tools/live/              # 隔离的只读 host/DDS 探针（不打包）
```

## 隔离的实时探针

`tools/live/` 保存 2026-11-26 从冻结的 `jcheng-manipulation` v1.0.0 基线迁移来的只读 host/DDS 探针及其 runner。它是操作者工具，边界独立：

- 不被 `jcheng_benchmark` 导入，setuptools 不安装它；
- `host` 模式只读主机计数器；`ros` 模式只读订阅，不发布、不调用服务、不打开设备；
- CI 只运行其 host-only 路径，并跳过机器人与 ROS 步骤；
- 它写出逐主机 JSON 快照，而不是 `benchmark-report` v1 文档，也不评估任何套件门限；
- `tests/test_live_probe_boundary.py` 拒绝发布者、设备、容器重启和运动相关标记，并检查 `src/` 从未引用它。

安全与用法见 [`tools/live/README.md`](tools/live/README.md)，测量结果见 [`docs/HOST_BENCHMARK.md`](docs/HOST_BENCHMARK.md)。

## 依赖

- Python 3.10 或更新版本（包声明 `requires-python >=3.10`）。CI 仅使用
  **Python 3.12**，对应 Jazzy/Ubuntu 24.04 默认工具链（2026-11-28）；
  本地 gate 在 Python 3.12 上通过。
- 运行时依赖 `PyYAML` 6.x；测试依赖 `pytest` 7.4+。
- 工具不需要 ROS 发行版、DDS 中间件、相机、串口、CAN 或 GPIO 设备，也不需要机器人访问权限。隔离探针在操作者运行时可以使用 ROS 2 环境和 SSH 访问机器人；工具与 CI 从不依赖它。

## 快速开始

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -e '.[test]'

# 查看并校验随仓发布的声明。
jcheng-benchmark list --dir benchmarks/suites
jcheng-benchmark validate --spec benchmarks/suites/template-position-accuracy.yaml

# 用仓内合成夹具运行工具自测。
# 这是自测，不是基准结果。
jcheng-benchmark run \
  --spec tests/fixtures/synthetic/suite.yaml \
  --data tests/fixtures/synthetic/samples.jsonl \
  --operator self-test \
  --json /tmp/benchmark-report.json \
  --markdown /tmp/benchmark-report.md

# 等价于 CI 的检查。
python3 -m pytest -q
bash scripts/check_repo_gate.sh
```

所有声明的门限通过时退出码为 `0`；门限失败为 `1`；结果不确定或输入非法为 `2`。退出码 `0` 表示“在声明的数据来源下通过了声明的门限”，不表示“已通过硬件验证”。

## 验证状态

| 结论 | 状态 | 证据 |
|---|---|---|
| 套件、样本与门限校验会拒绝非法输入 | 部分验证（合成） | `tests/test_runner.py`、`tests/test_cli.py` |
| 当前测试集（工具 + 隔离探针） | 93 项通过（85 工具 + 8 探针；L0/L1，2026-12-17） | `tests/`；`tools/live/tests/`；gate |
| 固定单元搬运草稿套件 | 草稿，仅离线/mock 夹具（2026-12-17）：正例夹具 9/10，反例类别可区分；无硬件或正式阈值 | `benchmarks/suites/fixed-cell-transfer-v1.yaml`；`tests/fixtures/fixed_cell_transfer/`；`tests/test_fixed_cell_transfer_fixture.py` |
| 物理单位指标声明匹配的 `source_unit` | 已验证（L1，2026-12-05）：缺失/不一致会被拒绝，报告回显；旧 m2 套件在运行时被拒 | `tests/test_runner.py`；`src/jcheng_benchmark/model.py`；`benchmarks/suites/jcr-mmr-002-action-error-v1.yaml` |
| 位置、标量与成功率指标会计算声明的聚合值 | 部分验证（合成） | `tests/test_stats.py`、`tests/test_runner.py` |
| 报告记录层级、数据来源、操作者、主机和两个 SHA-256 | 部分验证（合成） | `tests/test_reports.py`、gate 中的合成自测 |
| 已运行过录制数据回放套件 | 在范围内已验证：SGC 端到端（4 样本、1 次试验）、KIC 溯源（586 次丢弃、94 帧）、技能回放一致性（8 样本、3 组，inconclusive） | `evidence/`；`benchmarks/suites/` |
| 已运行过硬件基准 | 未验证 | 设计上无硬件访问 |
| 已测量只读 host/DDS 快照 | 已验证（硬件，只读；2026-11-17） | [`evidence/host_benchmark_20261117_session4/`](evidence/host_benchmark_20261117_session4/README.md)；迁移所得，未在本仓重跑 |

完整报告：[ACCEPTANCE.md](ACCEPTANCE.md)。状态词汇遵循组织[文档标准](https://github.com/JCHENG-Robotics/.github/blob/main/docs/documentation-standard.md)。

## 基准层级

| 层级 | 环境 | 允许的数据来源 |
|---|---|---|
| L0 | 契约/静态 | 不适用 |
| L1 | 单元 | `synthetic` 或 `mock` |
| L2 | Mock 集成 | `synthetic` 或 `mock` |
| L3 | Mock 端到端 | `synthetic` 或 `mock` |
| L4 | 回放 | `recorded`（或直接硬件录制的 `hardware`） |
| L5 | 硬件 | `hardware` |

加载器会拒绝“L4 + 合成/mock 数据”和“L5 + 非 hardware 数据”。

## 相关仓库

- [`jcheng-interfaces`](https://github.com/JCHENG-Robotics/jcheng-interfaces) — 契约来源；本仓库不定义跨仓契约。
- [`jcheng-perception`](https://github.com/JCHENG-Robotics/jcheng-perception) — 固定点、跨视角与时延录制的来源。
- [`jcheng-mobile`](https://github.com/JCHENG-Robotics/jcheng-mobile) — 激光里程计、SLAM 与 Nav2 录制的来源。
- [`jcheng-system`](https://github.com/JCHENG-Robotics/jcheng-system) — Mock 端到端与安全路径录制的来源。
- [`jcheng-ops`](https://github.com/JCHENG-Robotics/jcheng-ops) — 运维；不是基准消费者。
- [`jcheng-manipulation`](https://github.com/JerichoCheng/jcheng-manipulation) — 冻结的 v1.0.0 基线，提供了隔离的实时探针及其 2026-11-17 快照。
- [`.github`](https://github.com/JCHENG-Robotics/.github) — 生态路线图、变更日志、验收与分类。

## 许可

**待定。** 本仓库没有 `LICENSE` 文件；第三方与版权审查尚未关闭。详见 [LICENSE-REVIEW.md](LICENSE-REVIEW.md)。运行时依赖为 PyYAML（MIT），测试依赖为 pytest（MIT）。
