# 每日打卡记录器

一个零依赖的本地打卡工具，用来记录你每天固定要完成的事项，并支持提醒未完成任务。

## 1) 运行方式

在项目目录执行：

```bash
python3 checkin_tracker.py init
python3 checkin_tracker.py today
```

## 2) 常用命令

```bash
# 查看固定任务
python3 checkin_tracker.py list

# 添加/移除固定任务
python3 checkin_tracker.py add "写日报"
python3 checkin_tracker.py remove "写日报"

# 打卡（可用序号或任务名称）
python3 checkin_tracker.py checkin 1
python3 checkin_tracker.py checkin "运动30分钟"

# 取消打卡
python3 checkin_tracker.py uncheck 1

# 查看今日进度
python3 checkin_tracker.py today

# 查看历史（默认最近7天）
python3 checkin_tracker.py history --days 14

# 发送提醒（会尝试 macOS 系统通知）
python3 checkin_tracker.py remind
```

## 3) 数据位置

所有数据保存于：

- `data/checkin_data.json`

你可以备份这个文件来保存历史打卡记录。

## 4) 每日固定时间提醒（macOS）

你可以用 `crontab` 在固定时间自动提醒：

```bash
crontab -e
```

加入一行（示例：每天早上 9:00 提醒）：

```cron
0 9 * * * cd /Users/yueyangqi/Desktop/agent && /usr/bin/python3 checkin_tracker.py remind
```

如需多个提醒时间，继续追加多行 cron 规则即可。
