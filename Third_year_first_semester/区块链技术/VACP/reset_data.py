"""
重置所有后端数据

当 Anvil 重启后，需要运行这个脚本清空旧数据
"""
import os
import json

DATA_DIR = "backend/data"

# 要清空的文件
FILES_TO_RESET = [
    "task_inputs.json",
    "task_results.json",
    "deleted_tasks.json",
]

# 要保留但可选清空的文件
OPTIONAL_FILES = [
    "user_accounts.json",
    "user_sessions.json",
    "model_registry.json",
]

def reset_data():
    print("=" * 60)
    print("🔄 重置后端数据")
    print("=" * 60)
    
    # 清空任务相关数据
    for filename in FILES_TO_RESET:
        filepath = os.path.join(DATA_DIR, filename)
        if os.path.exists(filepath):
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({}, f)
            print(f"✅ 已清空: {filename}")
        else:
            print(f"⏭️  不存在: {filename}")
    
    print("\n" + "=" * 60)
    print("✅ 数据重置完成！")
    print("=" * 60)
    print("\n📌 下一步:")
    print("   1. 确保 Anvil 正在运行")
    print("   2. 运行: python deploy_contracts.py")
    print("   3. 重启后端: cd backend && python app.py")
    print("   4. 刷新前端页面")

if __name__ == "__main__":
    reset_data()

