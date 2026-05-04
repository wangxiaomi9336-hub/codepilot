"""多 Agent 编排器 - 协调所有 Agent 协作"""
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import config
from agents.scanner import ScannerAgent
from agents.security import SecurityAgent
from agents.quality import QualityAgent
from agents.deps import DepsAgent
from agents.refactor import RefactorAgent
from agents.test_gen import TestGenAgent
from utils.token_tracker import tracker


class Orchestrator:
    """多 Agent 编排器"""

    def __init__(self, verbose: bool = True):
        self.scanner = ScannerAgent()
        self.security = SecurityAgent()
        self.quality = QualityAgent()
        self.deps = DepsAgent()
        self.refactor = RefactorAgent()
        self.test_gen = TestGenAgent()
        self.verbose = verbose

    def _log(self, msg: str):
        if self.verbose:
            print(msg)

    def _read_code_samples(self, target_path: str, files_info: list) -> dict:
        """读取代码文件内容"""
        samples = {}
        for f in files_info[:40]:
            fpath = os.path.join(target_path, f["path"])
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as fh:
                    samples[f["path"]] = fh.read()
            except OSError:
                continue
        return samples

    def run_audit(self, target_path: str) -> dict:
        """运行完整审计流程"""
        start_time = time.time()
        target_path = os.path.abspath(target_path)

        self._log(f"\n{'='*60}")
        self._log(f"  CodePilot - AI 多 Agent 代码审计")
        self._log(f"{'='*60}")
        self._log(f"\n目标路径: {target_path}")

        # Step 1: Scanner Agent
        self._log("\n[1/5] Scanner Agent - 扫描代码结构...")
        scan_result = self.scanner.scan_directory(target_path)
        scan_analysis = self.scanner.analyze(target_path, scan_result)
        self._log(f"  扫描完成: {scan_result['total_files']} 文件, {scan_result['total_lines']} 行")
        self._log(f"  语言分布: {scan_result['languages']}")

        # Step 2: 并行运行 Security + Quality + Deps
        self._log("\n[2/5] 并行启动 Security / Quality / Deps Agent...")
        code_samples = self._read_code_samples(target_path, scan_result["files"])
        files_info = scan_result["files"]

        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = {
                executor.submit(self.security.audit, files_info, code_samples): "security",
                executor.submit(self.quality.analyze, files_info, code_samples): "quality",
                executor.submit(self.deps.scan_dependencies, target_path): "deps_scan",
            }

            results = {}
            for future in as_completed(futures):
                name = futures[future]
                try:
                    results[name] = future.result()
                    self._log(f"  {name} Agent 完成")
                except Exception as e:
                    results[name] = f"Agent 执行失败: {e}"
                    self._log(f"  {name} Agent 失败: {e}")

        deps_result = results.get("deps_scan", {})
        if isinstance(deps_result, dict):
            deps_report = self.deps.analyze(deps_result)
        else:
            deps_report = str(deps_result)

        security_report = results.get("security", "")
        quality_report = results.get("quality", "")

        # Step 3: Refactor Agent
        self._log("\n[3/5] Refactor Agent - 生成重构方案...")
        refactor_report = self.refactor.generate(
            security_report, quality_report, deps_report, code_samples
        )

        # Step 4: Test Agent
        self._log("\n[4/5] Test Agent - 生成测试用例...")
        test_report = self.test_gen.generate(files_info, code_samples, quality_report)

        # Step 5: 汇总
        self._log("\n[5/5] 生成审计报告...")
        elapsed = time.time() - start_time
        session_stats = tracker.get_session_stats()

        report = {
            "target": target_path,
            "scan": {
                "total_files": scan_result["total_files"],
                "total_lines": scan_result["total_lines"],
                "languages": scan_result["languages"],
                "analysis": scan_analysis,
            },
            "security": security_report,
            "quality": quality_report,
            "deps": deps_report,
            "refactor": refactor_report,
            "tests": test_report,
            "stats": {
                "elapsed_seconds": round(elapsed, 1),
                "token_usage": session_stats,
            },
        }

        self._log(f"\n{'='*60}")
        self._log(f"  审计完成! 耗时 {elapsed:.1f}s")
        self._log(f"  Token 消耗: {session_stats['total_tokens']:,}")
        self._log(f"  API 调用: {session_stats['api_calls']} 次")
        self._log(f"{'='*60}\n")

        return report
