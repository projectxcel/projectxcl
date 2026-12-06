# XCL uptime monitor

Runs on xcl-pool every 5 minutes (cron) and messages the admin on Telegram through @XCLTIPBOT
when a check fails twice in a row, again every 2 hours while it stays down, and once when it recovers.

    python3 /root/monitor/monitor.py --status   # see every check now
    python3 /root/monitor/monitor.py --test     # send a test alert

Config: /root/monitor/config.json ({"chat_id": "...", "repeat_minutes": 120}).
