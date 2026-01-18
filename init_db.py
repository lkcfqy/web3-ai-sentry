# init_db.py
import sqlite3

print("正在初始化数据库 'sentry.db'...")
con = sqlite3.connect('sentry.db')
cur = con.cursor()

# 表 1: 我们的“主数据集”，也是“动态坏地址名单”的来源
# label: 1 (坏地址), 0 (好地址), -1 (未标记)
cur.execute('''
CREATE TABLE IF NOT EXISTS address_dataset (
    address TEXT PRIMARY KEY,
    label INTEGER NOT NULL,
    balance_wei REAL,
    is_contract INTEGER,
    transaction_count INTEGER,
    address_age_days REAL,
    unique_incoming_count INTEGER,
    unique_outgoing_count INTEGER,
    avg_time_between_tx_hours REAL,
    interacted_with_bad_list INTEGER,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')
print("✅ 'address_dataset' 表创建成功 (用于训练和实时查询)。")

# 表 2: 我们的“哨兵任务队列”
# status: pending, processing, completed
cur.execute('''
CREATE TABLE IF NOT EXISTS task_queue (
    address TEXT PRIMARY KEY,
    block_num INTEGER,
    tx_hash TEXT,
    status TEXT NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')
print("✅ 'task_queue' 表创建成功 (用于哨兵)。")

con.commit()
con.close()
print("✅ 数据库 'sentry.db' 初始化完成。")