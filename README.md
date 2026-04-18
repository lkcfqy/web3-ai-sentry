# 🛡️ Web3 AI Sentry: 全链路智能安全哨兵 🤖

[![Python Version](https://img.shields.io/badge/python-3.10-blue.svg)](https://www.python.org/)
[![Web3.py](https://img.shields.io/badge/Web3.py-6.0+-orange.svg)](https://web3py.readthedocs.io/)
[![Scikit-learn](https://img.shields.io/badge/ML-Scikit--learn-green.svg)](https://scikit-learn.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> **"在代码即法律的 Web3 世界，AI 是你最后的防线。"** —— 为 Web3 生态打造的主动式、全自动 AI 风险识别与预警系统。

---

## 🌟 项目简介

**Web3 AI Sentry** 是一款基于机器学习的区块链主动防御工具。不同于传统的静态黑名单查询，本项目通过分析以太坊地址的**链上行为特征**（如交易频率、资金流向熵值、黑名单交互关联度等），利用**随机森林 (Random Forest)** 模型实现对潜在诈骗、钓鱼地址的实时识别与拦截。

系统集成了“实时区块监控”、“大规模并行特征提取”、“动态自主学习”以及“浏览器端可视化预警”四大核心能力。

---

## 🏗️ 系统架构

项目的核心采用**生产者-消费者 (Producer-Consumer)** 模型，确保在处理高频区块链数据时的稳定性与扩展性。

```mermaid
graph TD
    subgraph "⛓️ On-Chain Layer"
        A["Ethereum (Alchemy/Infura)"]
    end

    subgraph "🧠 Backend (Sentry Brain)"
        B["Block Listener (Producer)"]
        C[("SQLite: task_queue")]
        D["Analysis Workers (Pool)"]
        E["Random Forest Model"]
        F[("SQLite: address_dataset")]
        G["Flask API Server"]
    end

    subgraph "🌐 Client Layer"
        H["Chrome Extension"]
        I["Etherscan UI"]
    end

    A -->|"New Block Data"| B
    B -->|"Pending Tasks"| C
    C -->|"Consume"| D
    D -->|"Feature Extraction"| A
    D -.->|"Predict Risk"| E
    D -->|"Update Labels/Features"| F
    F -->|"High Confidence Risk"| G
    G -->|"Risk Reports"| H
    H -->|"UI Injections (Red Tags)"| I
```

---

## 🛠️ 核心功能

- 🕵️ **实时链上监控**：`BlockListener` 毫秒级侦测新区块，自动捕获活跃交易地址。
- 🧠 **AI 行为识别**：通过 Scikit-learn 训练的随机森林模型，对 8 维度特征进行非线性预测。
- 🔄 **主动学习闭环**：发现高危地址后，系统会自动将其加入动态黑名单，并实时反馈至分析系统。
- 🚨 **可视化风险拦截**：Chrome 插件直接在 Etherscan 页面注入红色风险标识，保护用户免受钓鱼攻击。
- ⚡ **高并发架构**：多进程 Worker 设计，完美适配 Etherscan API 的速率限制与处理需求。

---

## 📂 模块深度解析

### 1. 行为特征工程 (`analysis_worker.py`)
系统通过以下维度构建地址的“数字指纹”：
- **资金余量** (`balance_wei`): 识别僵尸号与空投号。
- **合约属性** (`is_contract`): 区分普通用户与恶意合约。
- **活跃度** (`transaction_count`, `address_age_days`): 计算地址的生命周期。
- **交互拓扑** (`unique_incoming/outgoing_count`): 分析资金流向的复杂程度。
- **黑名单关联** (`interacted_with_bad_list`): 采用核心关联算法计算其与已知钓鱼地址的间接联系。

### 2. 自动化调度 (`run_sentry.py`)
采用物理进程隔离，确保监听器（生产者）与分析器（消费者）互不干扰。当 CPU 负载过高时，可动态调整 `NUM_WORKERS` 数量。

---

## 🚀 快速上手

### 1. 环境准备
确保您的系统中安装了 Python 3.10+。建议使用 Conda 进行环境隔离：

```bash
# 克隆仓库
git clone https://github.com/lkcfqy/web3-ai-sentry.git
cd web3-ai-sentry

# 创建环境
conda env create -f environment.yml
conda activate web3-ai-sentry
```

### 2. 配置环境变量
在根目录创建 `.env` 文件，填入您的 API 密钥：

```ini
ALCHEMY_API_KEY=https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY
ETHERSCAN_API_KEY=YOUR_ETHERSCAN_KEY
```

> [!TIP]
> 建议使用 Sepolia 测试网进行初步运行，以减少 API 额度消耗。

### 3. 系统初始化
按顺序运行脚本以初始化数据库并训练初始模型：

```bash
# 初始化数据库结构
python init_db.py

# 种子数据注入 (可选)
python seed_database.py

# 训练 AI 模型
python train_model.py
```

### 4. 启动服务
您需要开启两个终端窗口分别运行：

```bash
# 终端 1: 启动哨兵核心系统 (监听 + 分析)
python run_sentry.py

# 终端 2: 启动 API 服务器 (为插件提供服务)
python api_server.py
```

---

## 🧩 插件安装

1. 打开 Chrome 浏览器，访问 `chrome://extensions/`。
2. 开启右上角的 **开发者模式**。
3. 点击 **加载已解压的扩展程序**。
4. 选择本项目中的 `sentry-chrome-extension` 文件夹。

---

## ⚠️ 免责声明
本项目基于机器学习预测，准确率取决于训练数据集的质量。识别结果仅供参考，不作为最终的安全建议。请在使用 Web3 钱包时务必谨慎操作。

---
*Built with ❤️ by Antigravity 🛸 to keep your Web3 journey safe!*
