# check_address.py (已修正: 数据库驱动)
import joblib
from web3 import Web3
import pandas as pd
from dotenv import load_dotenv
import os
import requests 
import time
import sqlite3

# --- 1. 初始化 ---
load_dotenv()
alchemy_url = os.getenv("ALCHEMY_API_KEY")
etherscan_api_key = os.getenv("ETHERSCAN_API_KEY")
ETHERSCAN_API_URL = "https://api-sepolia.etherscan.io/api"

try:
    model = joblib.load('security_model.pkl')
except FileNotFoundError:
    print("❌ 错误: security_model.pkl 未找到。请先运行 train_model.py。")
    exit()

w3 = Web3(Web3.HTTPProvider(alchemy_url))
if not w3.is_connected(): print("❌ 区块链连接失败！"); exit()

# --- 2. 动态加载“坏地址名单” (来自数据库) ---
def load_master_bad_list():
    try:
        con = sqlite3.connect('sentry.db')
        cur = con.cursor()
        cur.execute("SELECT address FROM address_dataset WHERE label = 1")
        addresses = set(row[0] for row in cur.fetchall())
        con.close()
        print(f"✅ 已加载 {len(addresses)} 个来自数据库的已知坏地址。")
        return addresses
    except Exception as e:
        print(f"❌ 加载坏地址列表失败: {e}")
        return set()
        
master_bad_list_set = load_master_bad_list()

# --- 3. 特征提取函数 ---

def get_transaction_history(address, etherscan_api_key):
    time.sleep(0.25) 
    params = { 'module': 'account', 'action': 'txlist', 'address': address, 'startblock': 0, 'endblock': 99999999, 'sort': 'asc', 'apikey': etherscan_api_key }
    try:
        response = requests.get(ETHERSCAN_API_URL, params=params)
        response.raise_for_status()
        data = response.json()
        return data['result'] if data['status'] == '1' else []
    except requests.RequestException: return None

def extract_realtime_features(address):
    global master_bad_list_set
    try:
        checksum_address = Web3.to_checksum_address(address)
        
        # 🔴 修正点
        balance = float(w3.eth.get_balance(checksum_address)) # <--- 修正：显式转换为 float
        
        code = w3.eth.get_code(checksum_address)
        is_contract = 1 if len(code) > 0 else 0
        
        tx_list = get_transaction_history(checksum_address, etherscan_api_key)
        if tx_list is None: return None
        
        transaction_count = len(tx_list)
        address_age_days, avg_time_between_tx_hours = 0, 0
        unique_incoming_count, unique_outgoing_count, interacted_with_bad_list = 0, 0, 0
        
        if transaction_count > 0:
            first_tx_timestamp = int(tx_list[0]['timeStamp'])
            address_age_days = (time.time() - first_tx_timestamp) / 86400
            incoming_addresses = set(tx['from'].lower() for tx in tx_list if tx.get('to') and tx['to'].lower() == address.lower())
            unique_incoming_count = len(incoming_addresses)
            outgoing_addresses = set(tx['to'].lower() for tx in tx_list if tx.get('to') and tx['from'].lower() == address.lower())
            unique_outgoing_count = len(outgoing_addresses)
            all_interacted_addresses = incoming_addresses.union(outgoing_addresses)
            
            if not all_interacted_addresses.isdisjoint(master_bad_list_set):
                interacted_with_bad_list = 1
                
            if transaction_count > 1:
                last_tx_timestamp = int(tx_list[-1]['timeStamp'])
                total_time_span_seconds = last_tx_timestamp - first_tx_timestamp
                if (transaction_count - 1) > 0:
                    avg_time_between_tx_seconds = total_time_span_seconds / (transaction_count - 1)
                    avg_time_between_tx_hours = avg_time_between_tx_seconds / 3600
        
        feature_data = [[ balance, is_contract, transaction_count, address_age_days, unique_incoming_count, unique_outgoing_count, avg_time_between_tx_hours, interacted_with_bad_list ]]
        feature_columns = [ 'balance_wei', 'is_contract', 'transaction_count', 'address_age_days', 'unique_incoming_count', 'unique_outgoing_count', 'avg_time_between_tx_hours', 'interacted_with_bad_list' ]
        
        return pd.DataFrame(feature_data, columns=feature_columns)
    except Exception as e:
        print(f"提取特征时发生错误: {e}")
        return None

# --- 4. 主循环 ---
def main():
    print("✅ AI 地址安全查询工具 (最终版) 已启动。")
    while True:
        address_to_check = input("\n请输入您要查询风险的以太坊地址 (输入 'exit' 退出): ").strip()
        
        if address_to_check.lower() == 'exit': break
        if not Web3.is_address(address_to_check):
            print("❌ 无效地址。"); continue

        print(f"\n正在分析地址: {address_to_check}...")
        features = extract_realtime_features(address_to_check.lower())
        
        if features is not None:
            prediction = model.predict(features)
            prediction_proba = model.predict_proba(features)
            
            if prediction[0] == 1:
                scam_probability = prediction_proba[0][1]
                print(f"🚨 [高风险] 🚨 - AI模型判定该地址为风险地址的概率为: {scam_probability:.2%}")
            else:
                safe_probability = prediction_proba[0][0]
                print(f"✅ [低风险] ✅ - AI模型判定该地址为正常地址的概率为: {safe_probability:.2%}")

if __name__ == '__main__':
    main()