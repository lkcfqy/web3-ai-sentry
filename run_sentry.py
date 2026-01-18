# run_sentry.py
import multiprocessing
import time
from block_listener import start_block_listener
from analysis_worker import start_analysis_worker

NUM_WORKERS = 5 # 对应 Etherscan 5 RPS 的限制

if __name__ == '__main__':
    print("--- 启动 AI Web3 安全预警机 (最终版) ---")

    listener_process = multiprocessing.Process(
        target=start_block_listener, 
        name="BlockListener"
    )

    worker_pool = []
    for i in range(NUM_WORKERS):
        p = multiprocessing.Process(
            target=start_analysis_worker,
            name=f"AnalysisWorker-{i+1}"
        )
        worker_pool.append(p)

    try:
        listener_process.start()
        print(f"✅ 区块监听器已启动。")

        time.sleep(2) 

        for p in worker_pool:
            p.start()
        print(f"✅ {NUM_WORKERS} 个分析工作站已启动。")
        print("\n--- 哨兵系统运行中... ---")

        listener_process.join()
        for p in worker_pool:
            p.join()

    except KeyboardInterrupt:
        print("\n--- 正在关闭所有进程... ---")
        if listener_process.is_alive(): listener_process.terminate()
        for p in worker_pool:
            if p.is_alive(): p.terminate()
        print("✅ 所有进程已安全关闭。")