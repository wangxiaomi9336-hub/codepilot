"""Token 用量追踪与统计"""
import json
import os
import time
from datetime import datetime, timedelta
from collections import defaultdict

import config


class TokenTracker:
    def __init__(self):
        self._ensure_dirs()
        self.session_tokens = {"input": 0, "output": 0, "cache_read": 0, "cache_create": 0}
        self.session_calls = 0
        self.session_start = time.time()
        self._history = self._load_history()

    def _ensure_dirs(self):
        os.makedirs(config.DATA_DIR, exist_ok=True)

    def _load_history(self):
        if os.path.exists(config.TOKEN_STATS_FILE):
            with open(config.TOKEN_STATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"records": [], "daily": {}}

    def _save_history(self):
        with open(config.TOKEN_STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(self._history, f, ensure_ascii=False, indent=2)

    def record(self, agent_name: str, input_tokens: int, output_tokens: int,
               cache_read: int = 0, cache_create: int = 0):
        """记录一次 API 调用的 token 消耗"""
        now = datetime.now()
        today = now.strftime("%Y-%m-%d")

        record = {
            "agent": agent_name,
            "input": input_tokens,
            "output": output_tokens,
            "cache_read": cache_read,
            "cache_create": cache_create,
            "total": input_tokens + output_tokens,
            "timestamp": now.isoformat(),
        }

        self._history["records"].append(record)

        if today not in self._history["daily"]:
            self._history["daily"][today] = {"input": 0, "output": 0, "total": 0, "calls": 0}
        self._history["daily"][today]["input"] += input_tokens
        self._history["daily"][today]["output"] += output_tokens
        self._history["daily"][today]["total"] += input_tokens + output_tokens
        self._history["daily"][today]["calls"] += 1

        self._save_history()

        self.session_tokens["input"] += input_tokens
        self.session_tokens["output"] += output_tokens
        self.session_tokens["cache_read"] += cache_read
        self.session_tokens["cache_create"] += cache_create
        self.session_calls += 1

    def get_session_stats(self) -> dict:
        """获取当前会话统计"""
        elapsed = time.time() - self.session_start
        total = self.session_tokens["input"] + self.session_tokens["output"]
        return {
            "total_tokens": total,
            "input_tokens": self.session_tokens["input"],
            "output_tokens": self.session_tokens["output"],
            "cache_read": self.session_tokens["cache_read"],
            "cache_create": self.session_tokens["cache_create"],
            "api_calls": self.session_calls,
            "elapsed_seconds": round(elapsed, 1),
        }

    def get_daily_stats(self, days: int = 7) -> list:
        """获取最近 N 天的统计"""
        result = []
        today = datetime.now().date()
        for i in range(days - 1, -1, -1):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            stats = self._history["daily"].get(date, {"input": 0, "output": 0, "total": 0, "calls": 0})
            result.append({"date": date, **stats})
        return result

    def get_agent_stats(self) -> dict:
        """按 Agent 统计 token 消耗"""
        agent_stats = defaultdict(lambda: {"total": 0, "calls": 0})
        for r in self._history["records"]:
            agent_stats[r["agent"]]["total"] += r["total"]
            agent_stats[r["agent"]]["calls"] += 1
        return dict(agent_stats)

    def get_total_stats(self) -> dict:
        """获取总统计"""
        total_input = sum(r["input"] for r in self._history["records"])
        total_output = sum(r["output"] for r in self._history["records"])
        return {
            "total_tokens": total_input + total_output,
            "total_input": total_input,
            "total_output": total_output,
            "total_calls": len(self._history["records"]),
            "active_days": len(self._history["daily"]),
        }


# 全局实例
tracker = TokenTracker()
