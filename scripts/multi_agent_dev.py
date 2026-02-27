#!/usr/bin/env python3
"""
多Agent协同开发脚本 - 适配已有MySQL表结构
"""

import argparse
import os
import subprocess

import pymysql
from pymysql.cursors import DictCursor


# ============ 配置 ============
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "123456",
    "database": "multi_agent_dev",
    "charset": "utf8mb4",
    "cursorclass": DictCursor
}

AGENT_BIN = os.path.expanduser("~/.nvm/versions/node/v22.22.0/bin/openclaw")


# ============ 数据库 ============
def get_connection():
    return pymysql.connect(**DB_CONFIG)


def get_tasks_by_type(conn, project_id: int, task_type: str):
    """获取指定类型的任务"""
    with conn.cursor(DictCursor) as cursor:
        cursor.execute(
            "SELECT * FROM tasks WHERE project_id = %s AND type = %s AND status = 'pending' ORDER BY priority",
            (project_id, task_type)
        )
        return cursor.fetchall()


def update_task_status(conn, task_id: int, status: str, result: str = ""):
    """更新任务状态"""
    with conn.cursor() as cursor:
        if status == "done":
            cursor.execute(
                "UPDATE tasks SET status = %s, description = %s, completed_at = NOW() WHERE id = %s",
                (status, result[:2000], task_id)
            )
        else:
            cursor.execute(
                "UPDATE tasks SET status = %s, description = %s WHERE id = %s",
                (status, result[:2000], task_id)
            )
        conn.commit()


def get_or_create_project(conn, name: str) -> int:
    """获取或创建项目"""
    with conn.cursor(DictCursor) as cursor:
        cursor.execute("SELECT id FROM projects WHERE name = %s", (name,))
        row = cursor.fetchone()
        if row:
            return row["id"]
        cursor.execute("INSERT INTO projects (name) VALUES (%s)", (name,))
        conn.commit()
        return cursor.lastrowid


# ============ Agent调用 ============
def call_agent(agent_id: str, prompt: str, timeout: int = 300) -> str:
    cmd = [AGENT_BIN, "agent", "--agent", agent_id, "--message", prompt, "--timeout", str(timeout)]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 30)
    return result.stdout if result.returncode == 0 else f"❌ Error: {result.stderr}"


# ============ 主程序 ============
def main():
    parser = argparse.ArgumentParser(description="多Agent协同开发")
    parser.add_argument("--project", required=True, help="项目名称")
    parser.add_argument("--type", choices=["requirement", "development", "research", "document"],
                       default="development", help="任务类型")
    parser.add_argument("--max", type=int, default=3, help="最多处理任务数")
    args = parser.parse_args()

    conn = get_connection()
    try:
        project_id = get_or_create_project(conn, args.project)
        print(f"\n🚀 项目: {args.project} (ID: {project_id})")
        print(f"📋 任务类型: {args.type}")
        print("=" * 50)

        # 获取pending任务
        tasks = get_tasks_by_type(conn, project_id, args.type)
        
        if not tasks:
            print(f"✅ 没有待处理的 {args.type} 任务")
            return

        print(f"📝 找到 {len(tasks)} 个待处理任务\n")

        # Agent映射
        agent_map = {
            "requirement": "product-manager",
            "development": "software-engineer",
            "research": "architect",
            "document": "documenter"
        }
        
        count = 0
        for task in tasks[:args.max]:
            task_id = task["id"]
            title = task["title"]
            assignee = task["assignee"] or agent_map.get(args.type, "software-engineer")
            
            print(f"\n📌 任务 #{task_id}: {title}")
            print(f"👤 处理者: {assignee}")
            print("-" * 30)
            
            # 更新为进行中
            update_task_status(conn, task_id, "in_progress", "开始处理...")
            
            # 调用Agent
            result = call_agent(assignee, f"你是{assignee}。任务：{title}", timeout=600)
            print(result[:500] if len(result) > 500 else result)
            
            # 更新为完成
            update_task_status(conn, task_id, "done", result)
            print(f"✅ 任务 {task_id} 已完成")
            
            count += 1
            
            if count >= args.max:
                break

        print(f"\n{'='*50}")
        print(f"✅ 完成 {count} 个任务")
        
    finally:
        conn.close()


if __name__ == "__main__":
    main()
