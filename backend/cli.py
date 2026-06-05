from __future__ import annotations

import argparse
import json
from pathlib import Path

from backend.exporters.manager import export_cli
from backend.models import ReportDataset
from backend.services.analyzer import analyze_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="工控渗透测试报告 Agent CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze = subparsers.add_parser("analyze", help="分析上游 Agent JSON 并导出报告")
    analyze.add_argument("input", type=Path, help="输入 JSON 文件")
    analyze.add_argument("--out", type=Path, default=Path("outputs/demo"), help="导出目录")

    args = parser.parse_args()
    if args.command == "analyze":
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        dataset = ReportDataset.model_validate(payload)
        result = analyze_dataset(dataset, report_id=args.out.name if args.out.name else None)
        paths = export_cli(result, args.out)
        print(f"报告编号: {result.report_id}")
        for file_format, path in paths.items():
            print(f"{file_format}: {path}")
