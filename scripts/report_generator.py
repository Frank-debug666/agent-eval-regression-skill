"""Evaluation report formats."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import markdown


def write_reports(output_dir: Path, suite: dict) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    lines = ["# Agent 评测报告", "", f"- 用例总数：{suite['total']}", f"- 通过：{suite['passed']}", f"- 失败：{suite['failed']}", f"- 成功率：{suite['success_rate']:.1%}", f"- 总耗时：{suite['total_duration_seconds']} 秒", "", "## 用例结果", "", "| 用例 | 状态 | 耗时 | 说明 |", "| --- | --- | --- | --- |"]
    for result in suite["results"]:
        lines.append(f"| `{result['id']}` | {'PASS' if result['passed'] else 'FAIL'} | {result['duration_seconds']}s | {result['description']} |")
    report = "\n".join(lines)
    (output_dir / "evaluation_results.json").write_text(json.dumps(suite, ensure_ascii=False, indent=2), encoding="utf-8")
    (output_dir / "evaluation_report.md").write_text(report, encoding="utf-8")
    (output_dir / "evaluation_report.html").write_text(f"<meta charset='utf-8'><style>body{{max-width:1000px;margin:40px auto;font:16px/1.6 Arial}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccc;padding:6px}}</style>{markdown.markdown(report, extensions=['tables'])}", encoding="utf-8")
    testsuite = ET.Element("testsuite", tests=str(suite["total"]), failures=str(suite["failed"]), time=str(suite["total_duration_seconds"]))
    for result in suite["results"]:
        case = ET.SubElement(testsuite, "testcase", name=result["id"], time=str(result["duration_seconds"]))
        if not result["passed"]:
            failure = ET.SubElement(case, "failure", message="Evaluation assertions failed")
            failure.text = json.dumps(result["checks"], ensure_ascii=False)
    ET.ElementTree(testsuite).write(output_dir / "junit_results.xml", encoding="utf-8", xml_declaration=True)

