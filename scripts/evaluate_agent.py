"""CLI for running deterministic agent evaluation cases."""

import argparse
from pathlib import Path

from evaluator import load_cases, run_suite
from report_generator import write_reports


def main() -> int:
    parser = argparse.ArgumentParser(description="运行 Agent Skill 确定性评测。")
    parser.add_argument("--cases", required=True)
    parser.add_argument("--base_dir", default=".")
    parser.add_argument("--output_dir", default="outputs")
    args = parser.parse_args()
    suite = run_suite(load_cases(Path(args.cases)), Path(args.base_dir).resolve())
    write_reports(Path(args.output_dir), suite)
    print(f"评测完成：{suite['passed']}/{suite['total']} 通过")
    return 0 if suite["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

