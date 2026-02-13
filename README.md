# 🛡️ Web3 AI Sentry 🤖✨

> A full-stack Web3 security defense system based on Machine Learning! It seamlessly integrates real-time on-chain monitoring, AI risk prediction, and a visual Chrome browser alert system. 🚀🌐

## 📖 Introduction 🌟

**Web3 AI Sentry** is a proactive blockchain security tool. 🛡️ Unlike traditional static blacklist queries, this project utilizes a **Random Forest** model to perform real-time behavioral analysis on Ethereum addresses, successfully identifying potential Scam and Phishing accounts! 🎣🚫

The system consists of two magical core components:
1. **Python Backend Brain 🧠**: Responsible for listening to the blockchain, extracting features, training the model, and providing API interfaces!
2. **Chrome Browser Extension 🧩**: When you visit Etherscan, it silently scans the page addresses and highlights high-risk addresses in warning red! 🚨

## ✨ Core Features 🛠️

* 🕵️ **Real-time On-chain Monitoring**: The `block_listener` continuously monitors new Ethereum blocks to automatically capture active addresses!
* 🧠 **AI Smart Analysis**: A multi-process architecture (`analysis_worker`) concurrently processes tasks, analyzing transaction frequency, fund flow graphs, and other features.
* 🔄 **Active Learning**: Discovered high-confidence risk addresses are automatically added to a dynamic blacklist, enhancing system defense in real-time! 📈
* 🚨 **Visual Alerts**: The Chrome extension directly marks risky addresses on the Etherscan page, so you don't even have to leave the current page! 👀
* ⚡ **High Concurrency Design**: Adopts a producer-consumer model, supports multi-Worker parallel analysis, and uses SQLite transaction locks to ensure data consistency. 🔒

## 🛠️ Tech Stack 💻

* **Backend**: Python 3.10 🐍, Flask, Web3.py, Multiprocessing
* **AI/Data**: Scikit-learn, Pandas, SQLite, Joblib 📊
* **Frontend**: JavaScript (ES6), Chrome Extension Manifest V3 🌐
* **Infrastructure**: Alchemy Node, Etherscan API 🏗️

## 📂 Project Structure 🗺️

```text
Web3-AI-Sentry/
├── 📂 Backend (Core Logic) 🧠
│   ├── init_db.py            # Initialize database schema
│   ├── seed_database.py      # Seed initial black/white lists
│   ├── train_model.py        # Train the initial AI model
│   ├── model_retrainer.py    # Incremental model retraining script
│   ├── run_sentry.py         # Start listener & analysis workers (Daemon)
│   ├── api_server.py         # Start Flask API server (for the extension)
│   ├── block_listener.py     # Block listening module
│   ├── analysis_worker.py    # Feature extraction & prediction module
│   └── check_address.py      # CLI query tool
│
├── 📂 Frontend (Chrome Extension) 🧩
│   ├── manifest.json         # Extension config (MV3)
│   ├── background.js         # Background service (API comms)
│   ├── content.js            # Page script (DOM manipulation & alerts)
│   ├── popup.html            # Extension popup UI
│   ├── popup.js              # Popup logic
│   └── sentry_styles.css     # Alert tag styles
│
├── .env                      # Environment variables config
├── environment.yml           # Conda dependencies config
├── requirements.txt          # Python pip dependencies
└── sentry.db                 # SQLite database (Auto-generated)

```

**

## 🚀 Quick Start 🏃‍♂️💨

### 1. Environment Setup 🌱

Clone the project and set up the environment. You can use Conda:

```bash
git clone [https://github.com/your-username/web3-ai-sentry.git](https://github.com/your-username/web3-ai-sentry.git)
cd web3-ai-sentry
conda env create -f environment.yml
conda activate web3-ai-sentry

```

*(Alternatively, you can use `pip install -r requirements.txt`)*

### 2. Configure API Keys 🔑

Create a `.env` file in the root directory and fill in your service provider keys:

```ini
ALCHEMY_API_KEY=[https://eth-sepolia.g.alchemy.com/v2/YOUR_ALCHEMY_KEY](https://eth-sepolia.g.alchemy.com/v2/YOUR_ALCHEMY_KEY)
ETHERSCAN_API_KEY=YOUR_ETHERSCAN_KEY

```

### 3. Initialize the System 🏗️

Run these scripts in order to build the "Brain":

```bash
# 1. Initialize database schema
python init_db.py

# 2. (Optional) Seed initial black/white lists (Requires bad_addresses.txt & good_addresses.txt)
python seed_database.py

# 3. Train the AI model
python train_model.py

```

*(Once successful, `sentry.db` and `security_model.pkl` will be generated!)* 🎉

### 4. Start Backend Services 🔌

Open **two** separate terminal windows to run the services:

**Terminal 1: Start Sentry System (Listener + Analysis) 🕵️‍♂️**

```bash
python run_sentry.py

```

*(The system will start listening to the blockchain and updating the DB!)*

**Terminal 2: Start API Server (For Extension) 📡**

```bash
python api_server.py

```

*(The API will run at `http://127.0.0.1:5000`)*

### 5. Install Chrome Extension 🧩

1. Open Chrome and navigate to `chrome://extensions/`.
2. Turn on **Developer mode** in the top right corner.
3. Click **Load unpacked**.
4. Select the project folder containing `manifest.json`.

## 🕹️ Usage Demo 🎬

1. Ensure backend services (`run_sentry.py` and `api_server.py`) are running.
2. Visit [Sepolia Etherscan](https://sepolia.etherscan.io/) and browse any transaction list.
3. **Auto-Detection**: When a high-risk address appears, you'll see a red tag next to it: `🚨 AI High Risk (99.2%)`.
4. **Manual Query**: Click the extension icon in the top right to manually assess an address! 🔍

## ⚠️ Notes & Disclaimer 🛑

* **API Limits**: Under default settings (`NUM_WORKERS=5`), you might hit the Etherscan free API rate limit (5 RPS). For production, please reduce the worker count or use a paid API! 💸
* **Database**: The project currently uses `SQLite`, perfect for single-machine deployment or testing. For large-scale deployments, modifying the code to support PostgreSQL is recommended! 🗄️

---

*Built with ❤️ to keep your Web3 journey safe! Happy coding and stay secure!* 🛡️✨
