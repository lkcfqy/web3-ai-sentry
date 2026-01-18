# seed_database.py (已修正)
import os
import time
import sqlite3
import requests
from dotenv import load_dotenv
from web3 import Web3

print("--- 数据库播种程序启动 ---")

# --- 1. 加载API (与 feature_extractor 相同) ---
load_dotenv()
alchemy_url = os.getenv("ALCHEMY_API_KEY")
etherscan_api_key = os.getenv("ETHERSCAN_API_KEY")
w3 = Web3(Web3.HTTPProvider(alchemy_url))
ETHERSCAN_API_URL = "https://api-sepolia.etherscan.io/api"

if not w3.is_connected() or not etherscan_api_key:
    print("❌ 连接失败，请检查 .env 文件。")
    exit()
print("✅ API 连接成功。")

# --- 2. 特征提取函数 (与 feature_extractor 相同) ---

def get_transaction_history(address, bad_list_set):
    # 播种时必须限速
    time.sleep(0.25)
    params = { 'module': 'account', 'action': 'txlist', 'address': address, 'startblock': 0, 'endblock': 99999999, 'sort': 'asc', 'apikey': etherscan_api_key }
    try:
        response = requests.get(ETHERSCAN_API_URL, params=params)
        response.raise_for_status()
        data = response.json()
        return data['result'] if data['status'] == '1' else []
    except requests.RequestException: return None

def get_features_for_address(address, bad_list_set):
    try:
        checksum_address = Web3.to_checksum_address(address)
        
        # 🔴 修正点
        balance = float(w3.eth.get_balance(checksum_address)) # <--- 修正：显式转换为 float
        
        code = w3.eth.get_code(checksum_address)
        is_contract = 1 if len(code) > 0 else 0
        
        tx_list = get_transaction_history(checksum_address, bad_list_set)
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
            
            if not all_interacted_addresses.isdisjoint(bad_list_set):
                interacted_with_bad_list = 1
                
            if transaction_count > 1:
                last_tx_timestamp = int(tx_list[-1]['timeStamp'])
                total_time_span_seconds = last_tx_timestamp - first_tx_timestamp
                if (transaction_count - 1) > 0:
                    avg_time_between_tx_seconds = total_time_span_seconds / (transaction_count - 1)
                    avg_time_between_tx_hours = avg_time_between_tx_seconds / 3600
        
        return {
            'address': address.lower(), 'balance_wei': balance, 'is_contract': is_contract,
            'transaction_count': transaction_count, 'address_age_days': address_age_days,
            'unique_incoming_count': unique_incoming_count, 'unique_outgoing_count': unique_outgoing_count,
            'avg_time_between_tx_hours': avg_time_between_tx_hours,
            'interacted_with_bad_list': interacted_with_bad_list
        }
    except Exception as e:
        print(f"  提取 {address} 时出错: {e}")
        return None

# --- 3. 播种主逻辑 ---
def main():
    con = sqlite3.connect('sentry.db')
    cur = con.cursor()
    
    with open('bad_addresses.txt', 'r') as f:
        bad_list_set_v1 = set(line.strip().lower() for line in f.readlines())
    
    address_files = {
        'bad_addresses.txt': 1,  # 标签为 1
        'good_addresses.txt': 0  # 标签为 0
    }
    
    total_added = 0
    for file_name, label in address_files.items():
        print(f"\n--- 正在处理 {file_name} (标签: {label}) ---")
        try:
            with open(file_name, 'r') as f:
                addresses = [line.strip() for line in f.readlines() if line.strip()]
                
            for i, addr in enumerate(addresses):
                print(f"  处理中 ({i+1}/{len(addresses)}): {addr[:15]}...")
                features = get_features_for_address(addr, bad_list_set_v1)
                
                if features:
                    features['label'] = label
                    try:
                        cur.execute("""
                        INSERT OR REPLACE INTO address_dataset (
                            address, label, balance_wei, is_contract, transaction_count, 
                            address_age_days, unique_incoming_count, unique_outgoing_count, 
                            avg_time_between_tx_hours, interacted_with_bad_list
                        ) VALUES (
                            :address, :label, :balance_wei, :is_contract, :transaction_count,
                            :address_age_days, :unique_incoming_count, :unique_outgoing_count,
                            :avg_time_between_tx_hours, :interacted_with_bad_list
                        )
                        """, features)
                        total_added += 1
                    except Exception as e:
                        print(f"  数据库插入失败: {e}")
                        
        except FileNotFoundError:
            print(f"❌ 警告: 未找到 {file_name}。跳过。")
    
    con.commit()
    con.close()
    print(f"\n✅ 数据库播种完成！共 {total_added} 个地址被存入 'address_dataset'。")

if __name__ == '__main__':
    main()