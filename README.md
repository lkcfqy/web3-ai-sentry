# web3-ai-sentry

Web3 AI Sentry 是一个以太坊地址风险识别原型。它用 SQLite 维护地址数据集和任务队列，用 Etherscan/Alchemy 提取链上特征，用随机森林训练风险模型，并通过 Flask API 与 Chrome 扩展在浏览器里展示风险提示。

## 当前状态

仓库包含完整的 MVP 组件：

- 初始化数据库。
- 从 `bad_addresses.txt` / `good_addresses.txt` 播种训练样本。
- 训练 `security_model.pkl`。
- 监听新区块并把活跃地址加入任务队列。
- 多进程 worker 提取 8 个地址特征并写回数据库。
- Flask API 提供 `/check_address`。
- Chrome 扩展扫描 Etherscan 页面中的地址并插入高风险标签。

这是安全研究原型，不是可靠的反诈产品。模型效果高度依赖样本质量、特征设计、API 稳定性和阈值选择。

## 主要文件

- `init_db.py`：创建 `address_dataset` 和 `task_queue`。
- `seed_database.py`：从地址列表提取特征并写入训练集。
- `train_model.py`：从 SQLite 读取标注样本并训练随机森林。
- `model_retrainer.py`：基于新增标注样本重新训练模型。
- `block_listener.py`：监听新区块，把交易目标地址写入任务队列。
- `analysis_worker.py`：消费任务、提取特征、预测风险、更新数据库。
- `run_sentry.py`：启动监听器和多个 worker。
- `api_server.py`：为浏览器扩展提供地址检查 API。
- `check_address.py`：命令行地址风险查询。
- `sentry-chrome-extension/`：Chrome 扩展。

## 环境准备

```bash
conda env create -f environment.yml
conda activate web3-ai-sentry
```

`api_server.py` 还会用到 `flask` 和 `flask-cors`，当前 `environment.yml` 没有列出它们，可手动补装：

```bash
pip install flask flask-cors
```

创建 `.env`：

```ini
ALCHEMY_API_KEY=https://eth-sepolia.g.alchemy.com/v2/YOUR_KEY
ETHERSCAN_API_KEY=YOUR_ETHERSCAN_KEY
```

注意：代码里的变量名叫 `ALCHEMY_API_KEY`，但实际读取的是 HTTP RPC URL。

## 启动流程

初始化数据库：

```bash
python init_db.py
```

注入种子地址特征：

```bash
python seed_database.py
```

训练模型：

```bash
python train_model.py
```

启动监听和分析：

```bash
python run_sentry.py
```

另开终端启动 API：

```bash
python api_server.py
```

安装浏览器扩展：

1. 打开 `chrome://extensions/`。
2. 开启开发者模式。
3. 选择“加载已解压的扩展程序”。
4. 选择 `sentry-chrome-extension/` 目录。

## 当前限制

- 代码默认使用 Sepolia Etherscan API 地址。
- 训练样本数量和质量需要人工维护。
- `analysis_worker.py` 只有在预测为高风险且概率超过 `0.90` 时才会把地址标记为坏地址。
- Chrome 扩展只做页面地址扫描和 API 查询，不会阻止交易。
- API 结果仅供辅助判断，不应作为唯一安全依据。

## 许可证

当前仓库未包含独立 `LICENSE` 文件。如需公开复用或分发，请先补充明确的开源许可证。
