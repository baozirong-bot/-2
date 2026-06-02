#!/usr/bin/env python3
import datetime as dt
import json
from pathlib import Path
import tkinter as tk
from tkinter import ttk


TASKS = [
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

DATA_DIR = Path(__file__).parent / "data"
DATA_FILE = DATA_DIR / "checkin_data.json"


def today_key() -> str:
    return dt.date.today().isoformat()


def load_data() -> dict:
    if not DATA_FILE.exists():
        return {"tasks": TASKS[:], "records": {}}
    with DATA_FILE.open("r", encoding="utf-8") as f:
        data = json.load(f)
    data.setdefault("tasks", TASKS[:])
    data.setdefault("records", {})
    return data


def save_data(data: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


class CheckinApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("每日打卡")
        self.root.configure(bg="#1e1e1e")
        self.root.resizable(False, False)

        self.data = load_data()
        self.data["tasks"] = TASKS[:]
        self.today = today_key()
        self.today_record = self.data["records"].setdefault(
            self.today, {task: False for task in TASKS}
        )
        for task in TASKS:
            self.today_record.setdefault(task, False)

        self.vars: dict[str, tk.BooleanVar] = {}
        self.progress_text = tk.StringVar()

        self._build_ui()
        self._refresh_progress()
        save_data(self.data)

    def _build_ui(self) -> None:
        title = tk.Label(
            self.root,
            text="每日打卡",
            fg="#f5f5f5",
            bg="#1e1e1e",
            font=("PingFang SC", 18, "bold"),
            pady=12,
        )
        title.pack()

        task_frame = tk.Frame(self.root, bg="#1e1e1e", padx=14, pady=4)
        task_frame.pack(fill="both", expand=True)

        for task in TASKS:
            var = tk.BooleanVar(value=bool(self.today_record.get(task, False)))
            self.vars[task] = var
            row = tk.Checkbutton(
                task_frame,
                text=task,
                variable=var,
                command=self.on_toggle,
                anchor="w",
                padx=10,
                pady=6,
                fg="#e0e0e0",
                bg="#1e1e1e",
                activeforeground="#ffffff",
                activebackground="#2a2a2a",
                selectcolor="#2a2a2a",
                highlightthickness=0,
                font=("PingFang SC", 12),
            )
            row.pack(fill="x")

        bottom = tk.Frame(self.root, bg="#1e1e1e", padx=14, pady=12)
        bottom.pack(fill="x")

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Dark.Horizontal.TProgressbar",
            troughcolor="#333333",
            background="#4caf50",
            bordercolor="#333333",
            lightcolor="#4caf50",
            darkcolor="#4caf50",
        )

        self.progressbar = ttk.Progressbar(
            bottom,
            style="Dark.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate",
            maximum=100,
        )
        self.progressbar.pack(fill="x")

        label = tk.Label(
            bottom,
            textvariable=self.progress_text,
            fg="#bdbdbd",
            bg="#1e1e1e",
            font=("PingFang SC", 11),
            pady=8,
        )
        label.pack()

    def on_toggle(self) -> None:
        for task in TASKS:
            self.today_record[task] = bool(self.vars[task].get())
        save_data(self.data)
        self._refresh_progress()

    def _refresh_progress(self) -> None:
        done = sum(1 for task in TASKS if self.vars[task].get())
        total = len(TASKS)
        percent = int((done / total) * 100) if total else 0
        self.progressbar["value"] = percent
        self.progress_text.set(f"今日完成进度：{done}/{total}（{percent}%）")


def main() -> None:
    root = tk.Tk()
    app = CheckinApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
