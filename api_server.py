# api_server.py
import joblib
import os
import sqlite3
import pandas as pd
from flask import Flask, request, jsonify
from web3 import Web3
from dotenv import load_dotenv

# --- 几乎从 check_address.py 完整复制而来 ---

load_dotenv()
alchemy_url = os.getenv("ALCHEMY_API_KEY")
etherscan_api_key = os.getenv("ETHERSCAN_API_KEY")
ETHERSCAN_API_URL = "https://api-sepolia.etherscan.io/api"

try:
    model = joblib.load('security_model.pkl')
except FileNotFoundError:
    print("❌ 错误: security_model.pkl 未找到。")
    exit()

w3 = Web3(Web3.HTTPProvider(alchemy_url))
if not w3.is_connected(): print("❌ 区块链连接失败！"); exit()

def load_master_bad_list():
    try:
        con = sqlite3.connect('sentry.db')
        cur = con.cursor()
        cur.execute("SELECT address FROM address_dataset WHERE label = 1")
        addresses = set(row[0] for row in cur.fetchall())
        con.close()
        print(f"✅ API服务: 已加载 {len(addresses)} 个坏地址。")
        return addresses
    except Exception as e:
        print(f"❌ API服务: 加载坏地址列表失败: {e}")
        return set()

master_bad_list_set = load_master_bad_list()

# 我们复用 check_address.py 的特征提取函数 (稍作修改)
from check_address import extract_realtime_features 

# --- Flask API 核心逻辑 ---

app = Flask(__name__)
print("✅ API 服务已启动，等待查询...")

@app.route('/check_address', methods=['GET'])
def check_address_api():
    address_to_check = request.args.get('address')

    if not address_to_check or not Web3.is_address(address_to_check):
        return jsonify({"error": "无效的以太坊地址"}), 400

    print(f"\n[API] 正在分析地址: {address_to_check}...")
    features_df = extract_realtime_features(address_to_check.lower())

    if features_df is None:
        return jsonify({"error": "提取特征失败 (可能API速率过快)"}), 500

    try:
        prediction = model.predict(features_df)
        prediction_proba = model.predict_proba(features_df)

        if prediction[0] == 1:
            scam_probability = prediction_proba[0][1]
            response_data = {
                "address": address_to_check,
                "risk": "high",
                "probability": f"{scam_probability:.2%}",
                "message": f"🚨 [高风险] 🚨 - AI模型判定风险概率为: {scam_probability:.2%}"
            }
        else:
            safe_probability = prediction_proba[0][0]
            response_data = {
                "address": address_to_check,
                "risk": "low",
                "probability": f"{safe_probability:.2%}",
                "message": f"✅ [低风险] ✅ - AI模型判定正常概率为: {safe_probability:.2%}"
            }
        return jsonify(response_data)

    except Exception as e:
        return jsonify({"error": f"模型预测失败: {e}"}), 500

if __name__ == '__main__':
    # 允许来自所有源的请求 (用于插件开发)
    from flask_cors import CORS
    CORS(app) 
    app.run(host='0.0.0.0', port=5000)