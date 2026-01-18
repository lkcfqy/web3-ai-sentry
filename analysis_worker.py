# analysis_worker.py (已修正: 数据库驱动)
import os
import time
import joblib
import sqlite3
import pandas as pd
import requests
import random
from dotenv import load_dotenv
from web3 import Web3

# --- 1. 初始化 ---
load_dotenv()
worker_id = os.getpid()
print(f"--- [Worker {worker_id}] AI 分析工作站启动... ---")

alchemy_url = os.getenv("ALCHEMY_API_KEY")
etherscan_api_key = os.getenv("ETHERSCAN_API_KEY")
ETHERSCAN_API_URL = "https://api-sepolia.etherscan.io/api"

try:
    model = joblib.load('security_model.pkl')
except FileNotFoundError:
    print(f"❌ [Worker {worker_id}] security_model.pkl 未找到。请先运行 train_model.py。")
    exit()

w3 = Web3(Web3.HTTPProvider(alchemy_url))
if not w3.is_connected(): print(f"❌ [Worker {worker_id}] 区块链连接失败。"); exit()

# --- 2. 动态加载“坏地址名单” (来自数据库) ---
def load_master_bad_list():
    try:
        con = sqlite3.connect('sentry.db')
        cur = con.cursor()
        cur.execute("SELECT address FROM address_dataset WHERE label = 1")
        addresses = set(row[0] for row in cur.fetchall())
        con.close()
        print(f"✅ [Worker {worker_id}] 加载了 {len(addresses)} 个来自数据库的已知坏地址。")
        return addresses
    except Exception as e:
        print(f"❌ [Worker {worker_id}] 加载坏地址列表失败: {e}")
        return set()
        
master_bad_list_set = load_master_bad_list()

# --- 3. 数据库交互函数 ---

def get_task_from_db():
    con = sqlite3.connect('sentry.db', isolation_level=None)
    cur = con.cursor()
    try:
        cur.execute("BEGIN IMMEDIATE")
        cur.execute("SELECT address, block_num, tx_hash FROM task_queue WHERE status = 'pending' ORDER BY created_at LIMIT 1")
        task = cur.fetchone()
        if task:
            cur.execute("UPDATE task_queue SET status = 'processing' WHERE address = ?", (task[0],))
        cur.execute("COMMIT")
        con.close()
        return task
    except Exception as e:
        cur.execute("ROLLBACK")
        con.close()
        return None
        
def complete_task_in_db(address, status):
    con = sqlite3.connect('sentry.db')
    cur = con.cursor()
    cur.execute("UPDATE task_queue SET status = ? WHERE address = ?", (status, address))
    con.commit()
    con.close()

def update_address_dataset(features, label):
    con = sqlite3.connect('sentry.db')
    cur = con.cursor()
    features['label'] = label
    features['last_updated'] = time.time()
    try:
        cur.execute("""
        INSERT OR REPLACE INTO address_dataset (
            address, label, balance_wei, is_contract, transaction_count, 
            address_age_days, unique_incoming_count, unique_outgoing_count, 
            avg_time_between_tx_hours, interacted_with_bad_list, last_updated
        ) VALUES (
            :address, :label, :balance_wei, :is_contract, :transaction_count,
            :address_age_days, :unique_incoming_count, :unique_outgoing_count,
            :avg_time_between_tx_hours, :interacted_with_bad_list, :last_updated
        )
        """, features)
        con.commit()
    except Exception as e:
        print(f"  [DB错误] 更新 'address_dataset' 失败: {e}")
    finally:
        con.close()

# --- 4. 特征提取 (与 seed_database 相同，但使用动态列表) ---

def get_transaction_history(address):
    time.sleep(1.0 + random.uniform(0.0, 0.2)) 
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
        
        tx_list = get_transaction_history(checksum_address)
        if tx_list is None: return None, "Etherscan API failed"
        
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
        
        features_dict = {
            'address': address.lower(), 'balance_wei': balance, 'is_contract': is_contract,
            'transaction_count': transaction_count, 'address_age_days': address_age_days,
            'unique_incoming_count': unique_incoming_count, 'unique_outgoing_count': unique_outgoing_count,
            'avg_time_between_tx_hours': avg_time_between_tx_hours,
            'interacted_with_bad_list': interacted_with_bad_list
        }
        df_features = pd.DataFrame([features_dict], columns=features_dict.keys())
        return features_dict, df_features, None
        
    except Exception as e:
        return None, None, str(e)

# --- 5. 主工作循环 ---
def start_analysis_worker():
    global master_bad_list_set, model
    print(f"\n--- [Worker {worker_id}] 已上岗，等待任务... ---")
    
    while True:
        task = get_task_from_db()
        if not task:
            time.sleep(5); continue

        address, block_num, tx_hash = task
        print(f"\n[Worker {worker_id}] 正在分析 [区块 {block_num}] 的地址: {address}...")
        
        features_dict, df_features, error = extract_realtime_features(address)
        if features_dict is None:
            print(f"  [Worker {worker_id}] 提取特征失败: {error}")
            complete_task_in_db(address, 'failed')
            continue

        try:
            prediction = model.predict(df_features.drop(columns=['address']))
            prediction_proba = model.predict_proba(df_features.drop(columns=['address']))
            
            final_label = -1
            
            if prediction[0] == 1:
                scam_probability = prediction_proba[0][1]
                if scam_probability > 0.90:
                    print("🚨🚨🚨 [高风险警报] 🚨🚨🚨")
                    print(f"  - Worker:   {worker_id}")
                    print(f"  - 风险地址:   {address} <--- [高风险]")
                    print(f"  - AI模型判定风险概率: {scam_probability:.2%}")
                    
                    final_label = 1
                    master_bad_list_set.add(address.lower())
                    print(f"  [学习] 地址 {address[:10]} 已实时加入动态坏地址列表。")
            
            update_address_dataset(features_dict, final_label)
            complete_task_in_db(address, 'completed')

        except Exception as e:
            print(f"  [Worker {worker_id}] AI 模型预测失败: {e}")
            complete_task_in_db(address, 'failed')
            
        if random.randint(1, 100) == 1:
            print(f"  [Worker {worker_id}] 正在刷新模型和坏地址列表...")
            model = joblib.load('security_model.pkl')
            master_bad_list_set = load_master_bad_list()

if __name__ == '__main__':
    start_analysis_worker()