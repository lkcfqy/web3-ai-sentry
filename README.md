# 🛡️ Web3 AI Sentry (链上安全哨兵)

> 一个基于机器学习的全栈 Web3 安全防御系统，集成了链上实时监听、AI 风险预测与 Chrome 浏览器可视化报警功能。


## 📖 项目简介

**Web3 AI Sentry** 是一个主动防御式的区块链安全工具。不同于传统的静态黑名单查询，本项目利用随机森林（Random Forest）模型对以太坊地址进行实时行为分析，识别潜在的诈骗（Scam）与钓鱼（Phishing）账户。

系统包含两个核心部分：

1.  **Python 后端大脑**：负责监听区块链、提取特征、训练模型并提供 API 接口。
2.  **Chrome 浏览器插件**：当用户访问 Etherscan 时，无感扫描页面地址，并对高风险地址进行红色高亮警示。

## ✨ 核心功能

  * **🕵️ 实时链上监听**：`block_listener` 持续监控以太坊新区块，自动捕获活跃地址。
  * **🧠 AI 智能分析**：多进程架构 (`analysis_worker`) 并发处理任务，分析交易频率、资金流向图谱等特征。
  * **🔄 主动学习 (Active Learning)**：发现高置信度风险地址后，自动将其加入动态黑名单，实时增强系统防御能力。
  * **🚨 可视化警报**：Chrome 插件直接在 Etherscan 页面标记风险地址，无需用户离开当前页面。
  * **⚡ 高并发设计**：采用生产者-消费者模型，支持多 Worker 并行分析，并使用 SQLite 事务锁保证数据一致性。

## 🛠️ 技术栈

  * **后端**: Python, Flask, Web3.py, Multiprocessing
  * **AI/数据**: Scikit-learn, Pandas, SQLite
  * **前端**: JavaScript (ES6), Chrome Extension Manifest V3
  * **基础设施**: Alchemy Node, Etherscan API

## 📂 项目结构

```text
Web3-AI-Sentry/
├── 📂 Backend (核心逻辑)
│   ├── init_db.py            # 初始化数据库表结构
│   ├── seed_database.py      # 播种初始黑/白名单数据
│   ├── train_model.py        # 训练初始 AI 模型
│   ├── model_retrainer.py    # 模型增量重训练脚本
│   ├── run_sentry.py         # 启动监听器和分析 Worker (后台守护进程)
│   ├── api_server.py         # 启动 Flask API 服务器 (供插件调用)
│   ├── block_listener.py     # 区块监听模块
│   ├── analysis_worker.py    # 特征提取与预测模块
│   └── check_address.py      # CLI 命令行查询工具
│
├── 📂 Frontend (Chrome 插件)
│   ├── manifest.json         # 插件配置文件 (MV3)
│   ├── background.js         # 后台服务 (API 通信)
│   ├── content.js            # 页面脚本 (DOM 操作与报警)
│   ├── popup.html            # 插件弹窗界面
│   ├── popup.js              # 弹窗逻辑
│   └── sentry_styles.css     # 警报标签样式
│
├── .env                      # 环境变量配置文件
├── requirements.txt          # Python 依赖库
└── sentry.db                 # SQLite 数据库 (自动生成)
```

## 🚀 快速开始

### 1\. 环境准备

首先，克隆项目并安装 Python 依赖：

```bash
git clone https://github.com/your-username/web3-ai-sentry.git
cd web3-ai-sentry
pip install -r requirements.txt
```

*(注：您需要自行创建 `requirements.txt`，包含 `web3`, `pandas`, `scikit-learn`, `flask`, `python-dotenv`, `requests`, `flask-cors` 等库)*

### 2\. 配置 API 密钥

在项目根目录创建一个 `.env` 文件，填入你的服务商 Key：

```ini
ALCHEMY_API_KEY=https://eth-sepolia.g.alchemy.com/v2/YOUR_ALCHEMY_KEY
ETHERSCAN_API_KEY=YOUR_ETHERSCAN_KEY
```

### 3\. 初始化系统

按顺序运行以下脚本以构建“大脑”：

```bash
# 1. 初始化数据库表结构
python init_db.py

# 2. (可选) 导入初始黑白名单数据
# 需确保目录下有 bad_addresses.txt 和 good_addresses.txt
python seed_database.py

# 3. 训练 AI 模型
python train_model.py
```

*成功后，目录下会生成 `sentry.db` 和 `security_model.pkl`。*

### 4\. 启动后端服务

您需要开启**两个**终端窗口分别运行不同的服务：

**终端 1：启动哨兵系统 (监听 + 分析)**

```bash
python run_sentry.py
```

> 此时系统开始监听区块链并更新数据库。

**终端 2：启动 API 服务器 (供插件连接)**

```bash
python api_server.py
```

> API 将运行在 `http://127.0.0.1:5000`。

### 5\. 安装 Chrome 插件

1.  打开 Chrome 浏览器，访问 `chrome://extensions/`。
2.  开启右上角的 **开发者模式 (Developer mode)**。
3.  点击 **加载已解压的扩展程序 (Load unpacked)**。
4.  选择本项目文件夹（包含 `manifest.json` 的目录）。

## 🕹️ 使用演示

1.  确保后端服务 (`run_sentry.py` 和 `api_server.py`) 正在运行。
2.  访问 [Sepolia Etherscan](https://sepolia.etherscan.io/) 并浏览任意交易列表。
3.  **自动检测**：当页面中出现高风险地址时，你会看到地址旁出现红色标签：`🚨 AI 高风险 (99.2%)`。
4.  **手动查询**：点击浏览器右上角的插件图标，输入地址进行手动风险评估。

## ⚠️ 注意事项

  * **API 限制**：默认配置下，Worker 数量 (`NUM_WORKERS=5`) 可能会触达 Etherscan 免费版 API 的速率限制 (5 RPS)。在生产环境中请降低 Worker 数量或使用付费 API。
  * **数据库**：项目目前使用 `SQLite`，适合单机部署或测试。大规模部署建议修改代码以支持 PostgreSQL。

