#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import subprocess
from pathlib import Path
from typing import Optional


DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "checkin_data.json"


DEFAULT_TASKS = [
    "万象会员积分",
    "京东积分",
    "咸鱼积分",
    "多邻国日语课",
    "大众点评积分",
    "支付宝积分",
    "支付宝红包",
    "移动积分",
    "美团积分",
    "风月签到",
    "宜家打卡",
]


def today_str() -> str:
    return dt.date.today().isoformat()


def load_data() -> dict:
    if not DATA_FILE.exists():
        return {"tasks": DEFAULT_TASKS[:], "records": {}}
    with DATA_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def ensure_today_record(data: dict, day: Optional[str] = None) -> dict:
    day = day or today_str()
    records = data.setdefault("records", {})
    if day not in records:
        records[day] = {task: False for task in data.get("tasks", [])}
    else:
        for task in data.get("tasks", []):
            records[day].setdefault(task, False)
    return records[day]


def cmd_init(_: argparse.Namespace) -> None:
    if DATA_FILE.exists():
        print(f"数据文件已存在：{DATA_FILE}")
        return
    data = {"tasks": DEFAULT_TASKS[:], "records": {}}
    save_data(data)
    print("已初始化打卡记录器。默认任务：")
    for i, task in enumerate(data["tasks"], start=1):
        print(f"{i}. {task}")


def cmd_list(_: argparse.Namespace) -> None:
    data = load_data()
    tasks = data.get("tasks", [])
    if not tasks:
        print("当前没有固定任务，请先添加。")
        return
    print("固定任务：")
    for i, task in enumerate(tasks, start=1):
        print(f"{i}. {task}")


def cmd_add(args: argparse.Namespace) -> None:
    data = load_data()
    task = args.task.strip()
    if not task:
        print("任务内容不能为空。")
        return
    if task in data["tasks"]:
        print("任务已存在，无需重复添加。")
        return
    data["tasks"].append(task)
    for day in data.get("records", {}):
        data["records"][day][task] = False
    save_data(data)
    print(f"已添加任务：{task}")


def cmd_remove(args: argparse.Namespace) -> None:
    data = load_data()
    task = args.task.strip()
    if task not in data["tasks"]:
        print("未找到该任务。")
        return
    data["tasks"].remove(task)
    for day in data.get("records", {}):
        data["records"][day].pop(task, None)
    save_data(data)
    print(f"已移除任务：{task}")


def cmd_checkin(args: argparse.Namespace) -> None:
    data = load_data()
    tasks = data.get("tasks", [])
    if not tasks:
        print("还没有固定任务，请先添加。")
        return

    record = ensure_today_record(data)
    target = args.task.strip()

    matches = [t for t in tasks if t == target]
    if not matches and target.isdigit():
        idx = int(target)
        if 1 <= idx <= len(tasks):
            matches = [tasks[idx - 1]]

    if not matches:
        print("未找到对应任务，请使用任务名称或序号。")
        return

    task_name = matches[0]
    record[task_name] = True
    save_data(data)
    print(f"打卡成功：{task_name}（{today_str()}）")


def cmd_uncheck(args: argparse.Namespace) -> None:
    data = load_data()
    tasks = data.get("tasks", [])
    if not tasks:
        print("还没有固定任务，请先添加。")
        return

    record = ensure_today_record(data)
    target = args.task.strip()

    matches = [t for t in tasks if t == target]
    if not matches and target.isdigit():
        idx = int(target)
        if 1 <= idx <= len(tasks):
            matches = [tasks[idx - 1]]

    if not matches:
        print("未找到对应任务，请使用任务名称或序号。")
        return

    task_name = matches[0]
    record[task_name] = False
    save_data(data)
    print(f"已取消打卡：{task_name}（{today_str()}）")


def cmd_today(_: argparse.Namespace) -> None:
    data = load_data()
    tasks = data.get("tasks", [])
    if not tasks:
        print("当前没有固定任务。")
        return

    record = ensure_today_record(data)
    save_data(data)
    done = sum(1 for t in tasks if record.get(t))
    total = len(tasks)
    print(f"今日打卡（{today_str()}）：{done}/{total}")
    for i, task in enumerate(tasks, start=1):
        flag = "✅" if record.get(task) else "⬜"
        print(f"{i}. {flag} {task}")


def cmd_history(args: argparse.Namespace) -> None:
    data = load_data()
    records = data.get("records", {})
    if not records:
        print("暂无历史记录。")
        return

    days = sorted(records.keys(), reverse=True)[: args.days]
    tasks = data.get("tasks", [])
    for day in days:
        rec = records.get(day, {})
        done = sum(1 for t in tasks if rec.get(t))
        total = len(tasks)
        print(f"\n{day}  {done}/{total}")
        for task in tasks:
            flag = "✅" if rec.get(task) else "⬜"
            print(f"- {flag} {task}")


def send_macos_notification(title: str, message: str) -> bool:
    script = f'display notification "{message}" with title "{title}"'
    try:
        subprocess.run(["osascript", "-e", script], check=True, capture_output=True)
        return True
    except Exception:
        return False


def cmd_remind(_: argparse.Namespace) -> None:
    data = load_data()
    tasks = data.get("tasks", [])
    if not tasks:
        print("当前没有固定任务，无法提醒。")
        return

    record = ensure_today_record(data)
    pending = [task for task in tasks if not record.get(task)]
    save_data(data)

    if not pending:
        title = "今日打卡"
        msg = "太棒了，今天的任务全部完成！"
    else:
        title = "今日打卡提醒"
        msg = "未完成： " + "、".join(pending[:4])
        if len(pending) > 4:
            msg += " ..."

    pushed = send_macos_notification(title, msg)
    print(msg)
    print("系统通知已发送。" if pushed else "系统通知发送失败（可继续使用终端提醒）。")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="每日固定任务打卡记录器")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="初始化数据文件")
    p_init.set_defaults(func=cmd_init)

    p_list = sub.add_parser("list", help="查看固定任务")
    p_list.set_defaults(func=cmd_list)

    p_add = sub.add_parser("add", help="添加固定任务")
    p_add.add_argument("task", help="任务内容")
    p_add.set_defaults(func=cmd_add)

    p_remove = sub.add_parser("remove", help="移除固定任务")
    p_remove.add_argument("task", help="任务内容")
    p_remove.set_defaults(func=cmd_remove)

    p_checkin = sub.add_parser("checkin", help="打卡任务（名称或序号）")
    p_checkin.add_argument("task", help="任务名称或任务序号")
    p_checkin.set_defaults(func=cmd_checkin)

    p_uncheck = sub.add_parser("uncheck", help="取消打卡任务（名称或序号）")
    p_uncheck.add_argument("task", help="任务名称或任务序号")
    p_uncheck.set_defaults(func=cmd_uncheck)

    p_today = sub.add_parser("today", help="查看今日任务完成情况")
    p_today.set_defaults(func=cmd_today)

    p_history = sub.add_parser("history", help="查看历史记录")
    p_history.add_argument("--days", type=int, default=7, help="查看最近几天（默认7）")
    p_history.set_defaults(func=cmd_history)

    p_remind = sub.add_parser("remind", help="提醒未完成任务")
    p_remind.set_defaults(func=cmd_remind)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
