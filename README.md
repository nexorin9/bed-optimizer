# 住院床位实时智能调度系统

基于 Google OR-Tools 多目标优化算法，为护士长提供住院床位分配推荐方案。

## 核心功能

- **床位状态数据模型**：Bed、Patient、Department 三个核心数据类
- **约束求解引擎**：基于 OR-Tools 的 MIP 求解器，支持硬约束（急诊优先、男女分床、科室配额）和软约束（等待时长最小化、病区均衡）
- **CLI 推荐工具**：命令行快速获取床位分配方案
- **Web 可视化面板**：床位热力图、等待队列时间轴、推荐方案展示
- **REST API**：FastAPI 封装的优化服务

## 技术栈

- Python 3.11+（OR-Tools、pandas、FastAPI、Pydantic）
- HTML/CSS/JS（可视化前端，无外部依赖）
- Docker（可选部署）

## 项目结构

```
bed-optimizer/
├── bed_optimizer/          # 核心模块
│   ├── models/             # 数据模型
│   ├── solver/             # 约束求解引擎
│   ├── rules/              # 约束规则
│   ├── cli/                # 命令行工具
│   ├── api/                # FastAPI 服务
│   ├── tools/              # 辅助工具
│   └── web/                # Web 前端
├── config/                 # 配置文件
├── data/                   # 数据目录
└── requirements.txt
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 生成模拟数据
python -m bed_optimizer.data_simulator --output data/hospital_layout.json

# 运行优化（dry-run）
python -m bed_optimizer.cli run --dry-run

# 启动 API 服务
python run_api.py
```

## 核心模块说明

### 数据模型（models/）

- `Bed`：床位（bed_id, ward, dept, status, patient_id, gender, emergency_level, admitted_at, locked_reason）
- `Patient`：患者（patient_id, name, gender, age, dept, emergency_level, wait_time_hours, diagnosis）
- `Department`：科室（dept_id, name, quota, occupied, emergency_beds）

### 约束规则（rules/）

- 硬约束：急诊优先、科室配额、男女分床
- 软约束：等待时长最小化、病区负载均衡

### 求解器（solver/）

基于 OR-Tools MCP 的多目标优化求解器，输入床位状态+患者列表+约束配置，输出最优分配方案。

## API 端点

- `POST /optimize` - 获取优化分配方案
- `GET /beds/{ward_id}` - 查询病区床位状态
- `PUT /beds/{bed_id}` - 更新床位状态
- `GET /waiting-list` - 获取等待队列
- `POST /emergency-insert` - 急诊患者快速插队

## CLI 命令

```bash
# 优化分配
python -m bed_optimizer.cli run --dry-run
python -m bed_optimizer.cli run --apply

# 约束冲突检测
python -m bed_optimizer.cli detect-conflicts

# 急诊插队
python -m bed_optimizer.cli emergency-insert <patient_id>
```

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |