"""
Windows 定时任务设置脚本
用于配置 AI News Collector 每日定时执行
"""

import os
import sys
import subprocess
import argparse

def get_python_path():
    """获取Python解释器路径"""
    return sys.executable

def create_scheduled_task():
    """创建Windows定时任务"""
    python_path = get_python_path()
    script_path = os.path.join(os.path.dirname(__file__), "ai_news_collector.py")

    task_name = "AINewsCollector"
    # 每日早上8点执行
    trigger_time = "08:00"

    # 使用schtasks命令创建任务
    command = [
        "schtasks",
        "/create",
        "/tn", task_name,
        "/tr", f'"{python_path}" "{script_path}" --collect',
        "/sc", "daily",
        "/st", trigger_time,
        "/f"  # 如果存在则覆盖
    ]

    try:
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ 定时任务创建成功!")
            print(f"   任务名称: {task_name}")
            print(f"   执行时间: 每日 {trigger_time}")
            print(f"   执行脚本: {script_path}")
            return True
        else:
            print(f"❌ 创建失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def delete_scheduled_task():
    """删除定时任务"""
    task_name = "AINewsCollector"

    command = [
        "schtasks",
        "/delete",
        "/tn", task_name,
        "/f"
    ]

    try:
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ 定时任务已删除")
            return True
        else:
            print(f"❌ 删除失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def show_task_status():
    """查看定时任务状态"""
    task_name = "AINewsCollector"

    command = [
        "schtasks",
        "/query",
        "/tn", task_name,
        "/fo", "list",
        "/v"
    ]

    try:
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode == 0:
            print(result.stdout)
        else:
            print(f"❌ 查询失败或任务不存在")
            print(f"   提示: 使用 --setup 创建定时任务")
    except Exception as e:
        print(f"❌ 错误: {e}")

def run_now():
    """立即执行收集"""
    from ai_news_collector importAINewsCollector
    collector =AINewsCollector()
    filepath = collector.run()
    print(f"\n📄 文档已生成: {filepath}")

def main():
    parser = argparse.ArgumentParser(description="AI News Collector 定时任务管理")
    parser.add_argument("--setup", action="store_true", help="创建每日定时任务")
    parser.add_argument("--remove", action="store_true", help="删除定时任务")
    parser.add_argument("--status", action="store_true", help="查看任务状态")
    parser.add_argument("--run", action="store_true", help="立即执行收集")

    args = parser.parse_args()

    if args.setup:
        create_scheduled_task()
    elif args.remove:
        delete_scheduled_task()
    elif args.status:
        show_task_status()
    elif args.run:
        run_now()
    else:
        parser.print_help()
        print("\n📌 快速开始:")
        print("   1. 设置每日定时任务: python scheduler_setup.py --setup")
        print("   2. 立即执行收集: python scheduler_setup.py --run")
        print("   3. 查看任务状态: python scheduler_setup.py --status")
        print("   4. 删除定时任务: python scheduler_setup.py --remove")

if __name__ == "__main__":
    main()
