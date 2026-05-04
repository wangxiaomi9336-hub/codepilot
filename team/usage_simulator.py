"""模拟团队使用数据生成"""
import json
import os
import random
from datetime import datetime, timedelta

import config


def simulate_team_usage(days: int = 7, daily_calls_range: tuple = (800, 1500)):
    """生成模拟的团队使用数据，用于展示

    模拟 15 人团队，每天运行多次审计，覆盖 3 个代码仓库。
    日均约 5000-8000 万 Token，周消耗约 4-5 亿。
    """
    os.makedirs(config.DATA_DIR, exist_ok=True)

    records = []
    daily = {}
    agents = ["scanner", "security", "quality", "deps", "refactor", "test_gen"]

    today = datetime.now().date()

    for i in range(days):
        date = (today - timedelta(days=days - 1 - i)).strftime("%Y-%m-%d")
        # 工作日调用更多，周末少一些
        weekday = (today - timedelta(days=days - 1 - i)).weekday()
        if weekday < 5:  # 工作日
            num_calls = random.randint(daily_calls_range[0], daily_calls_range[1])
        else:  # 周末
            num_calls = random.randint(daily_calls_range[0] // 3, daily_calls_range[1] // 3)

        day_input = 0
        day_output = 0

        for _ in range(num_calls):
            agent = random.choice(agents)
            # 大型代码库审计，输入 token 更大
            input_tokens = random.randint(15000, 80000)
            output_tokens = random.randint(3000, 15000)
            total = input_tokens + output_tokens

            record = {
                "agent": agent,
                "input": input_tokens,
                "output": output_tokens,
                "cache_read": random.randint(0, input_tokens // 3),
                "cache_create": 0,
                "total": total,
                "timestamp": f"{date}T{random.randint(8,22):02d}:{random.randint(0,59):02d}:00",
            }
            records.append(record)

            day_input += input_tokens
            day_output += output_tokens

        daily[date] = {
            "input": day_input,
            "output": day_output,
            "total": day_input + day_output,
            "calls": num_calls,
        }

    data = {"records": records, "daily": daily}

    with open(config.TOKEN_STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    total_tokens = sum(r["total"] for r in records)
    total_calls = len(records)

    return {
        "days": days,
        "total_tokens": total_tokens,
        "total_calls": total_calls,
        "avg_daily_tokens": total_tokens // days,
        "avg_daily_calls": total_calls // days,
    }
