#!/usr/bin/env python3
"""从仓库内的证据导出并核对论文指标。"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from statistics import mean
from typing import Any, Dict, Iterable, List


REPO_ROOT = Path(__file__).resolve().parent.parent
EXPORT_DIR = REPO_ROOT / "data" / "paper_metric_exports"
REFERENCE_DIR = EXPORT_DIR / "reference_tables"
STRUCTURED_DIR = EXPORT_DIR / "generated_structured_json"
LOG_DIR = EXPORT_DIR / "logs"
SUMMARY_JSON = EXPORT_DIR / "current_plot_metrics_alignment.json"
SUMMARY_MD = EXPORT_DIR / "current_plot_metrics_alignment.md"
SOURCE_SUMMARY_DIR = EXPORT_DIR / "source_summaries"

DEFAULT_REFERENCE_OUT_DIR = REFERENCE_DIR
DEFAULT_STRUCTURED_DIR = STRUCTURED_DIR
DEFAULT_LOG_DIR = LOG_DIR

METHOD_SUMMARY_JSON = SOURCE_SUMMARY_DIR / "method_comparison_metrics.json"
ABLATION_SUMMARY_JSON = SOURCE_SUMMARY_DIR / "ablation_ohos10_full_metrics_summary.json"
KB_TRANSFER_JSON = SOURCE_SUMMARY_DIR / "kb_transfer_ohos10_summary.json"
ADOPTION_JSON = SOURCE_SUMMARY_DIR / "rq4_ohos10_experience_adoption.json"
OHOS_ARCHIVE_JSON = (
    REPO_ROOT
    / "data"
    / "paper_artifacts"
    / "deepseek_v4_pro_ohos10_0613_harness_fixed_v2"
    / "results"
    / "ohos_metrics_deepseek-v4-pro-ohos10-full-0613-1_harness_fixed_v2.json"
)
OSS8_ARCHIVE_JSON = (
    REPO_ROOT
    / "data"
    / "paper_artifacts"
    / "deepseek_v4_pro_oss8_rq2_minimal"
    / "results"
    / "summary.json"
)

METHOD_ORDER = ["Ours", "Claude Code", "RustPrint", "C2Rust", "C2SaferRust", "EvoC2Rust", "Tymcrat"]
METRIC_COLUMNS = {
    "ICompRate": ("incremental_compile_rate", "incremental"),
    "TestPass": ("test_pass_rate", "tests"),
    "Unsafe": ("raw_unsafe_rate", "raw_unsafe"),
    "RequiredUnsafe": ("required_unsafe_rate", "required_unsafe"),
}
OSS8_TEST_COUNTS = {"urlparser": 3, "avl": 2, "ht": 1, "qsort": 6, "buffer": 14, "rgba": 10, "quadtree": 4, "genann": 12}
ADOPTION_COUNTS = {
    "target_prompts": 632,
    "knowledge_guided_prompts": 530,
    "interface_prompts": 505,
    "fragment_prompts": 398,
    "mapped_functions": 528,
    "module_structural_reuse": 260,
    "module_domain_reuse": 430,
}
ADOPTION_RATES = {
    "knowledge_guided_prompts": ("target_prompts", "83.86"),
    "module_structural_reuse": ("mapped_functions", "49.24"),
    "module_domain_reuse": ("mapped_functions", "81.44"),
}
CSV_NAME_BY_RQ = {
    "rq1": "rq1_method_metric_avg.csv",
    "rq2": "rq2_method_metric_avg.csv",
    "rq3": "rq3_method_metric_avg.csv",
    "rq4": "rq4_method_metric_avg.csv",
    "kb_transfer": "kb_transfer_ohos10_summary.csv",
    "adoption": "rq4_ohos10_experience_adoption.csv",
}
STRUCTURED_NAME_BY_RQ = {
    "rq1": "rq1_ohos10_method_comparison.json",
    "rq2": "rq2_oss8_method_comparison.json",
    "rq3": "rq3_ohos10_ablation.json",
    "rq4": "rq4_case_evidence.json",
    "kb_transfer": "kb_transfer_ohos10_summary.json",
    "adoption": "rq4_ohos10_experience_adoption.json",
}
RQ_SECTION_TITLES = {
    "rq1": "RQ1: OHOS test5",
    "rq2": "RQ2: test_module",
    "rq3": "RQ3: Ablation Study",
    "rq4": "RQ4: Knowledge Base Ablation",
}


def load_json(path: Path) -> Dict[str, Any]:
    """读取 JSON 文件，缺失时直接报错。"""
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Dict[str, Any]) -> None:
    """写入格式化 JSON。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_csv(path: Path, fieldnames: List[str], rows: Iterable[Dict[str, str]]) -> None:
    """写入 CSV 表。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def repo_relative_path(path: Path | str) -> str:
    """转换为仓库相对路径，便于结果可移植。"""
    candidate = Path(path)
    try:
        rel = candidate.resolve().relative_to(REPO_ROOT.resolve())
    except ValueError:
        return str(path)
    return "." if not rel.parts else rel.as_posix()


def maybe_number(value: Any) -> float | None:
    """解析可比较的数值；文本证据列不参与 metric diff。"""
    if value is None:
        return None
    text = str(value).strip()
    if not text or text == "--":
        return None
    try:
        return round(float(text), 2)
    except ValueError:
        return None


def pct(value: float | int | None) -> str:
    """把 0-1 比例格式化为百分数数值字符串。"""
    if value is None:
        return "--"
    return f"{float(value) * 100:.2f}"


def display_pct(value: float | int | None) -> str:
    """把 0-1 比例格式化为带百分号的展示字符串。"""
    if value is None:
        return "--"
    return f"{float(value) * 100:.2f}%"


def comparison_rows(
    entries: List[Dict[str, Any]], projects: List[str], columns: List[str]
) -> List[Dict[str, str]]:
    """核对分项目计数与宏平均，再格式化方法对比表。"""
    rows = []
    for entry in entries:
        method = entry["method"]
        members = entry["projects"]
        if [row["project"] for row in members] != projects:
            raise AssertionError(f"{method}: unexpected project list")
        output = {"Method": method}
        for column in columns:
            macro_key, key = METRIC_COLUMNS[column]
            rates = []
            for row in members:
                metric = row[key]
                num, den = metric["num"], metric["den"]
                if not 0 <= num <= den:
                    raise AssertionError(f"{method} {row['project']} {column}: invalid counts {num}/{den}")
                rate = num / den if den else 0.0
                if rate != metric["rate"]:
                    raise AssertionError(f"{method} {row['project']} {column}: count and rate disagree")
                rates.append(rate)
            actual = pct(entry["metrics"][macro_key])
            if pct(mean(rates)) != actual:
                raise AssertionError(f"{method} {column}: project counts and macro average disagree")
            output[column] = actual
        rows.append(output)
    return rows


def method_rows(method_summary: Dict[str, Any], suite: str) -> List[Dict[str, str]]:
    """提取 RQ1/RQ2 方法对比主表。"""
    entries = {item["method"]: item for item in method_summary["summaries"][suite]}
    if suite == "OSS8":
        for method, entry in entries.items():
            counts = {row["project"]: row["tests"]["den"] for row in entry["projects"]}
            if counts != OSS8_TEST_COUNTS:
                raise AssertionError(f"{method}: unexpected OSS8 test denominators {counts}")
            if method in {"Ours", "Claude Code", "C2Rust", "RustPrint"}:
                passes = {row["project"]: row["tests"]["num"] for row in entry["projects"]}
                expected = dict(OSS8_TEST_COUNTS)
                if method == "RustPrint":
                    expected["avl"] = 1
                if passes != expected:
                    raise AssertionError(f"{method}: unexpected OSS8 passes {passes}")
    return comparison_rows(
        [entries[method] for method in METHOD_ORDER],
        method_summary["project_sets"][suite],
        list(METRIC_COLUMNS),
    )


def adoption_rows(report: Dict[str, Any], projects: List[str]) -> List[Dict[str, str]]:
    """核对 Table 9 的十个模块、合计及比例。"""
    aliases = {"shared__12e38ea922f7": "shared_12", "shared__541f4e547bdb": "shared_541"}
    modules = [aliases.get(project, project.split("__", 1)[0]) for project in projects]
    counts = report["projects"]
    if sorted(row["project"] for row in counts) != sorted(modules):
        raise AssertionError("Table 9: unexpected module list")
    pooled = report["pooled"]
    for key, expected in ADOPTION_COUNTS.items():
        observed = sum(row[key] for row in counts)
        if observed != pooled[key] or observed != expected:
            raise AssertionError(f"Table 9 {key}: expected {expected}, got {observed}; pooled {pooled[key]}")
    output = [
        {"Module": row["project"], **{key: str(row[key]) for key in ADOPTION_COUNTS}}
        for row in counts
    ]
    total = {"Module": "Pooled", **{key: str(pooled[key]) for key in ADOPTION_COUNTS}}
    for key, (denominator, expected) in ADOPTION_RATES.items():
        rate_key = f"{key}_rate"
        actual = pooled[key] / pooled[denominator]
        if actual != pooled[rate_key] or pct(actual) != expected:
            raise AssertionError(f"Table 9 {rate_key}: expected {expected}%, got {display_pct(actual)}")
        total[rate_key] = expected
        for row in output:
            row[rate_key] = ""
    return [*output, total]


def ablation_rows(ablation_summary: Dict[str, Any]) -> List[Dict[str, str]]:
    """提取 RQ3 消融主表。"""
    rows: List[Dict[str, str]] = []
    for group in ablation_summary["groups"]:
        summary = group["summary"]
        rows.append(
            {
                "Group": group["group"],
                "Setting": group["setting"],
                "ICompRate": pct(summary["incremental_compile"]["macro_project_average"]),
                "TestPass": pct(summary["test_pass"]["macro_project_average"]),
                "Unsafe": pct(summary["raw_unsafe"]["macro_project_average"]),
                "RequiredUnsafe": pct(summary["required_unsafe"]["macro_project_average"]),
            }
        )
    return rows


def rq4_rows() -> List[Dict[str, str]]:
    """记录论文 RQ4 的定性证据索引。"""
    return [
        {
            "Case": "manager",
            "Boundary": "HDF service event notification",
            "Evidence": "His2Trans preserves the system-visible event path and cleanup logic.",
            "PaperSection": "RQ4 Historical Knowledge Reuse Analysis",
        },
        {
            "Case": "shared_12",
            "Boundary": "HDF SBuf wire-format serialization",
            "Evidence": "His2Trans preserves external HdfSbufRead*/Write* calls and passes 15/15 tests.",
            "PaperSection": "RQ4 Historical Knowledge Reuse Analysis",
        },
    ]


def assert_key_numbers(
    ohos_rows: List[Dict[str, str]],
    oss8_rows: List[Dict[str, str]],
    rq3_rows: List[Dict[str, str]],
    kb_rows: List[Dict[str, str]],
) -> List[str]:
    """断言 RQ1–RQ3 和 Table 8 的论文宏平均值。"""
    checks = []
    expected = {
        "RQ1": {
            "Ours": ("100.00", "94.92", "16.35", "8.48"),
            "Claude Code": ("100.00", "80.08", "33.67", "14.00"),
            "RustPrint": ("80.00", "40.25", "6.19", "3.12"),
            "C2Rust": ("99.58", "67.50", "58.11", "13.82"),
            "C2SaferRust": ("79.99", "40.92", "27.63", "8.54"),
            "EvoC2Rust": ("0.00", "0.00", "1.16", "0.28"),
            "Tymcrat": ("9.09", "0.00", "38.03", "17.73"),
        },
        "RQ2": {
            "Ours": ("100.00", "100.00", "8.59", "2.94"),
            "Claude Code": ("100.00", "100.00", "4.04", "1.84"),
            "RustPrint": ("100.00", "93.75", "0.00", "0.00"),
            "C2Rust": ("100.00", "100.00", "42.88", "21.55"),
            "C2SaferRust": ("100.00", "46.88", "24.19", "10.08"),
            "EvoC2Rust": ("22.30", "12.50", "1.33", "0.31"),
            "Tymcrat": ("49.14", "0.00", "17.29", "11.27"),
        },
        "RQ3": {
            "A1": ("95.82", "39.29", "15.95", "7.19"),
            "A2": ("100.00", "94.92", "22.52", "9.83"),
            "A3": ("100.00", "94.92", "16.35", "8.48"),
        },
        "Table 8": {
            "Claude Code-only": ("100.00", "80.08", "33.67"),
            "Claude Code + KB": ("100.00", "83.92", "32.05"),
            "His2Trans": ("100.00", "94.92", "16.35"),
        },
    }
    tables = {"RQ1": ohos_rows, "RQ2": oss8_rows, "RQ3": rq3_rows, "Table 8": kb_rows}
    for table, rows in tables.items():
        label = "Group" if table == "RQ3" else "Method"
        if [row[label] for row in rows] != list(expected[table]):
            raise AssertionError(f"{table}: unexpected row labels")
        for row in rows:
            name = row[label]
            for column, want in zip(METRIC_COLUMNS, expected[table][name]):
                actual = row[column]
                if actual != want:
                    raise AssertionError(f"{table} {name} {column}: expected {want}, got {actual}")
                checks.append(f"{table} {name} {column}: {actual}")
    return checks


def markdown_table(title: str, rows: List[Dict[str, str]], columns: List[str]) -> str:
    """生成简单 Markdown 表格。"""
    lines = [f"## {title}", ""]
    lines.append("| " + " | ".join(columns) + " |")
    lines.append("| " + " | ".join(["---"] + ["---:"] * (len(columns) - 1)) + " |")
    for row in rows:
        lines.append("| " + " | ".join(row[col] for col in columns) + " |")
    lines.append("")
    return "\n".join(lines)


def render_markdown_tables(tables: Dict[str, Dict[str, Any]]) -> str:
    """兼容旧测试入口，渲染任意 RQ 表。"""
    parts: List[str] = []
    for rq_key in ["rq1", "rq2", "rq3", "rq4"]:
        table = tables.get(rq_key)
        if not table:
            continue
        parts.append(markdown_table(RQ_SECTION_TITLES[rq_key], table["rows"], table["columns"]))
    return "\n".join(parts).rstrip() + "\n"


def load_reference_metrics(reference_out_dir: Path) -> Dict[str, Dict[str, Dict[str, float | None]]]:
    """读取 reference CSV 中的数值指标。"""
    reference: Dict[str, Dict[str, Dict[str, float | None]]] = {}
    for rq_key, csv_name in CSV_NAME_BY_RQ.items():
        path = reference_out_dir / csv_name
        if not path.is_file():
            continue
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            fieldnames = list(reader.fieldnames or [])
            if not fieldnames:
                continue
            name_col = fieldnames[0]
            rows: Dict[str, Dict[str, float | None]] = {}
            for row in reader:
                metrics = {
                    key: maybe_number(value)
                    for key, value in row.items()
                    if key != name_col and maybe_number(value) is not None
                }
                rows[str(row[name_col])] = metrics
            reference[rq_key] = rows
    return reference


def compute_actual_metrics(structured_json_dir: Path) -> Dict[str, Dict[str, Dict[str, float | None]]]:
    """从当前 structured JSON 中读取数值指标。"""
    actual: Dict[str, Dict[str, Dict[str, float | None]]] = {}
    for rq_key, json_name in STRUCTURED_NAME_BY_RQ.items():
        path = structured_json_dir / json_name
        if not path.is_file():
            continue
        rows = load_json(path).get("rows") or []
        table: Dict[str, Dict[str, float | None]] = {}
        for row in rows:
            name_col = next(key for key in ("Method", "Group", "Case", "Module") if key in row)
            metrics = {
                key: maybe_number(value)
                for key, value in row.items()
                if key != name_col and maybe_number(value) is not None
            }
            table[str(row[name_col])] = metrics
        actual[rq_key] = table
    return actual


def build_summary_payload(
    ohos_rows: List[Dict[str, str]],
    oss8_rows: List[Dict[str, str]],
    rq3: List[Dict[str, str]],
    rq4: List[Dict[str, str]],
    kb_rows: List[Dict[str, str]],
    adoption: List[Dict[str, str]],
    checks: List[str],
) -> Dict[str, Any]:
    """组装当前论文指标总览。"""
    return {
        "metric_policy": "Macro project average for method and ablation tables unless a row explicitly reports micro evidence.",
        "sources": {
            "method_comparison": str(METHOD_SUMMARY_JSON.relative_to(REPO_ROOT)),
            "ablation": str(ABLATION_SUMMARY_JSON.relative_to(REPO_ROOT)),
            "ohos_archive": str(OHOS_ARCHIVE_JSON.relative_to(REPO_ROOT)),
            "oss8_archive": str(OSS8_ARCHIVE_JSON.relative_to(REPO_ROOT)),
            "kb_transfer": str(KB_TRANSFER_JSON.relative_to(REPO_ROOT)),
            "adoption": str(ADOPTION_JSON.relative_to(REPO_ROOT)),
        },
        "key_number_checks": checks,
        "tables": {
            "rq1_ohos10_method_comparison": ohos_rows,
            "rq2_oss8_method_comparison": oss8_rows,
            "rq3_ohos10_ablation": rq3,
            "rq4_case_evidence": rq4,
            "kb_transfer_ohos10": kb_rows,
            "rq4_ohos10_experience_adoption": adoption,
        },
    }


def write_markdown_summary(payload: Dict[str, Any]) -> None:
    """写入当前论文指标 Markdown 总览。"""
    tables = payload["tables"]
    parts = [
        "# Current Paper Metrics Alignment",
        "",
        payload["metric_policy"],
        "",
        "## Key Number Checks",
        "",
    ]
    parts.extend(f"- {item}" for item in payload["key_number_checks"])
    parts.append("")
    parts.append(
        markdown_table(
            "RQ1: OpenHarmony Module Dataset",
            tables["rq1_ohos10_method_comparison"],
            ["Method", "ICompRate", "TestPass", "Unsafe", "RequiredUnsafe"],
        )
    )
    parts.append(
        markdown_table(
            "RQ2: Open-Source Project Dataset",
            tables["rq2_oss8_method_comparison"],
            ["Method", "ICompRate", "TestPass", "Unsafe", "RequiredUnsafe"],
        )
    )
    parts.append(
        markdown_table(
            "RQ3: Ablation Study",
            tables["rq3_ohos10_ablation"],
            ["Group", "Setting", "ICompRate", "TestPass", "Unsafe", "RequiredUnsafe"],
        )
    )
    parts.append(
        markdown_table(
            "RQ4: Historical Knowledge Reuse Cases",
            tables["rq4_case_evidence"],
            ["Case", "Boundary", "Evidence", "PaperSection"],
        )
    )
    parts.append(
        markdown_table(
            "Table 8. OHOS10 Knowledge Base Transfer",
            tables["kb_transfer_ohos10"],
            ["Method", "ICompRate", "TestPass", "Unsafe"],
        )
    )
    adoption = tables["rq4_ohos10_experience_adoption"]
    parts.append(markdown_table("Table 9. OHOS10 Knowledge Delivery and Adoption", adoption, list(adoption[-1])))
    SUMMARY_MD.write_text("\n".join(parts).rstrip() + "\n", encoding="utf-8")


def export_current_plot_metrics(
    reference_out_dir: Path = DEFAULT_REFERENCE_OUT_DIR,
    structured_json_dir: Path = DEFAULT_STRUCTURED_DIR,
    log_dir: Path = DEFAULT_LOG_DIR,
    rerun: bool = False,
) -> Dict[str, Any]:
    """兼容旧入口，导出当前论文指标并返回相对路径摘要。"""
    del log_dir, rerun
    main()
    return {
        "repo_root": ".",
        "reference_out_dir": repo_relative_path(reference_out_dir),
        "structured_json_dir": repo_relative_path(structured_json_dir),
        "differences": {},
    }


def main() -> int:
    """导出当前论文口径指标。"""
    method_summary = load_json(METHOD_SUMMARY_JSON)
    ablation_summary = load_json(ABLATION_SUMMARY_JSON)
    load_json(OHOS_ARCHIVE_JSON)
    load_json(OSS8_ARCHIVE_JSON)

    ohos_rows = method_rows(method_summary, "OHOS10")
    oss8_rows = method_rows(method_summary, "OSS8")
    rq3 = ablation_rows(ablation_summary)
    rq4 = rq4_rows()
    kb_report = load_json(KB_TRANSFER_JSON)
    kb_rows = comparison_rows(
        kb_report["summaries"], method_summary["project_sets"]["OHOS10"], ["ICompRate", "TestPass", "Unsafe"]
    )
    adoption_report = load_json(ADOPTION_JSON)
    adoption = adoption_rows(adoption_report, method_summary["project_sets"]["OHOS10"])
    checks = assert_key_numbers(ohos_rows, oss8_rows, rq3, kb_rows)
    checks.extend(f"Table 9 {key}: {value}" for key, value in adoption[-1].items() if key != "Module")

    write_csv(
        REFERENCE_DIR / "rq1_method_metric_avg.csv",
        ["Method", "ICompRate", "TestPass", "Unsafe", "RequiredUnsafe"],
        ohos_rows,
    )
    write_csv(
        REFERENCE_DIR / "rq2_method_metric_avg.csv",
        ["Method", "ICompRate", "TestPass", "Unsafe", "RequiredUnsafe"],
        oss8_rows,
    )
    write_csv(
        REFERENCE_DIR / "rq3_method_metric_avg.csv",
        ["Group", "Setting", "ICompRate", "TestPass", "Unsafe", "RequiredUnsafe"],
        rq3,
    )
    write_csv(
        REFERENCE_DIR / "rq4_method_metric_avg.csv",
        ["Case", "Boundary", "Evidence", "PaperSection"],
        rq4,
    )

    write_json(STRUCTURED_DIR / "rq1_ohos10_method_comparison.json", {"rows": ohos_rows})
    write_json(STRUCTURED_DIR / "rq2_oss8_method_comparison.json", {"rows": oss8_rows})
    write_json(STRUCTURED_DIR / "rq3_ohos10_ablation.json", {"rows": rq3})
    write_json(STRUCTURED_DIR / "rq4_case_evidence.json", {"rows": rq4})

    for key, rows, report in [
        ("kb_transfer", kb_rows, kb_report),
        ("adoption", adoption, adoption_report),
    ]:
        write_csv(REFERENCE_DIR / CSV_NAME_BY_RQ[key], list(rows[-1]), rows)
        write_json(STRUCTURED_DIR / STRUCTURED_NAME_BY_RQ[key], {**report, "rows": rows})

    payload = build_summary_payload(ohos_rows, oss8_rows, rq3, rq4, kb_rows, adoption, checks)
    write_json(SUMMARY_JSON, payload)
    write_markdown_summary(payload)
    print(f"wrote {SUMMARY_MD.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
