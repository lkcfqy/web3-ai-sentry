# model_retrainer.py
import pandas as pd
import sqlite3
import time
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

print("--- AI 模型再训练程序 (最终版) ---")

# --- 1. 加载所有已标记的数据 (V1 + 新发现的) ---
try:
    con = sqlite3.connect('sentry.db')
    # 我们只选择有标签 (0 或 1) 且特征完整的地址进行训练
    df = pd.read_sql_query("SELECT * FROM address_dataset WHERE label IN (0, 1)", con)
    con.close()
    df = df.dropna()
    print(f"✅ 数据库加载成功，包含 {len(df)} 条总训练记录。")
except Exception as e:
    print(f"❌ 数据库加载失败: {e}")
    exit()

if len(df) < 10: # 样本太少
    print("❌ 训练样本不足。退出。")
    exit()

# --- 2. 训练 (与 train_model.py 相同) ---
features = [
    'balance_wei', 'is_contract', 'transaction_count', 'address_age_days', 
    'unique_incoming_count', 'unique_outgoing_count',
    'avg_time_between_tx_hours', 'interacted_with_bad_list'
]
target = 'label'

X = df[features]
y = df[target]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
print("\n正在训练新版 AI 模型...")
model.fit(X_train, y_train)
print("✅ 新模型训练完成！")

# --- 3. 评估并保存 ---
print("\n--- 新模型评估报告 ---")
y_pred = model.predict(X_test)
print(classification_report(y_test, y_pred, target_names=['正常地址 (0)', '诈骗地址 (1)']))

# 备份旧模型
if os.path.exists('security_model.pkl'):
    backup_name = f'security_model_backup_{int(time.time())}.pkl'
    os.rename('security_model.pkl', backup_name)
    print(f"\n已备份旧模型为: {backup_name}")

joblib.dump(model, 'security_model.pkl')
print(f"✅ 新版模型已成功覆盖: security_model.pkl")
print("下次启动 analysis_worker.py 时将自动加载新模型。")

if __name__ == '__main__':
    pass # 此脚本直接运行