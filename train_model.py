# train_model.py (修改版: 从 SQLite 读取)
import pandas as pd
import sqlite3
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

print("--- AI 模型训练程序 (读取数据库) ---")

# --- 步骤 1: 加载数据集 (从数据库) ---
try:
    con = sqlite3.connect('sentry.db')
    # 我们只选择有标签 (0 或 1) 且特征完整的地址进行训练
    df = pd.read_sql_query("SELECT * FROM address_dataset WHERE label IN (0, 1)", con)
    con.close()
    df = df.dropna()
    print(f"✅ 数据库加载成功，包含 {len(df)} 条训练记录。")
except Exception as e:
    print(f"❌ 数据库加载失败: {e}")
    exit()

# --- 步骤 2: 定义特征 (X) 和标签 (y) ---
features = [
    'balance_wei', 'is_contract', 'transaction_count', 'address_age_days', 
    'unique_incoming_count', 'unique_outgoing_count',
    'avg_time_between_tx_hours', 'interacted_with_bad_list'
]
target = 'label' # (我们的数据库列名叫 'label')

X = df[features]
y = df[target]

# --- 步骤 3: 划分训练集和测试集 ---
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# --- 步骤 4: 训练模型 ---
model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
print("\n正在训练 V1 模型...")
model.fit(X_train, y_train)
print("✅ 模型训练完成！")

# --- 步骤 5: 评估模型 ---
print("\n--- 模型评估 ---")
y_pred = model.predict(X_test)
print(classification_report(y_test, y_pred, target_names=['正常地址 (0)', '诈骗地址 (1)']))

# --- 步骤 6: 保存模型 ---
joblib.dump(model, 'security_model.pkl')
print(f"\n✅ 模型已成功保存为: security_model.pkl")