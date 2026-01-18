# block_listener.py
import os
import time
import sqlite3
from dotenv import load_dotenv
from web3 import Web3

print("--- 区块监听器 (生产者) 启动... ---")
load_dotenv()
alchemy_url = os.getenv("ALCHEMY_API_KEY")
w3 = Web3(Web3.HTTPProvider(alchemy_url))

if not w3.is_connected():
    print("❌ 监听器连接 Alchemy 失败！")
    exit()

print(f"✅ 监听器连接成功，当前区块: {w3.eth.block_number}")

def add_task_to_db(address, block_num, tx_hash):
    """将新地址任务插入 'task_queue'"""
    try:
        con = sqlite3.connect('sentry.db')
        cur = con.cursor()
        # 忽略已存在的地址
        cur.execute(
            "INSERT OR IGNORE INTO task_queue (address, block_num, tx_hash, status) VALUES (?, ?, ?, 'pending')",
            (address.lower(), block_num, tx_hash)
        )
        con.commit()
        con.close()
        return cur.rowcount 
    except Exception as e:
        print(f"  [DB错误] 插入任务 {address} 失败: {e}")
        return 0

def start_block_listener():
    print("\n--- 区块监听器已启动，开始监控新区块... ---")
    processed_blocks = set()

    while True:
        try:
            latest_block_number = w3.eth.block_number

            if latest_block_number not in processed_blocks:
                print(f"\n[监听器] 发现新区块: {latest_block_number}")
                processed_blocks.add(latest_block_number)

                block = w3.eth.get_block(latest_block_number, full_transactions=True)

                new_tasks_added = 0
                for tx in block.transactions:
                    to_address = tx.get('to')
                    if to_address:
                        new_tasks_added += add_task_to_db(to_address, latest_block_number, tx.hash.hex())

                if new_tasks_added > 0:
                    print(f"  [监听器] 已将 {new_tasks_added} 个 *新* 地址放入数据库任务队列。")

            time.sleep(5) 

        except Exception as e:
            print(f"[监听器] 发生错误: {e}")
            time.sleep(10)

if __name__ == '__main__':
    start_block_listener()