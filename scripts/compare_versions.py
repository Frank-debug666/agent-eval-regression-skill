"""Compare candidate evaluation results with a baseline."""

import argparse
import json
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="比较评测结果与历史基线。")
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--output", default="outputs/regression_report.md")
    args = parser.parse_args()
    baseline = json.loads(Path(args.baseline).read_text(encoding="utf-8"))
    candidate = json.loads(Path(args.candidate).read_text(encoding="utf-8"))
    rate_delta = candidate["success_rate"] - baseline["success_rate"]
    duration_delta = candidate["total_duration_seconds"] - baseline["total_duration_seconds"]
    regressed = rate_delta < 0
    report = "\n".join([
        "# Agent 回归比较", "",
        f"- 基线成功率：{baseline['success_rate']:.1%}",
        f"- 候选成功率：{candidate['success_rate']:.1%}",
        f"- 成功率变化：{rate_delta:+.1%}",
        f"- 总耗时变化：{duration_delta:+.4f} 秒",
        f"- 结论：{'发现回归' if regressed else '未发现成功率回归'}",
    ])
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    print(report)
    return 1 if regressed else 0


if __name__ == "__main__":
    raise SystemExit(main())

