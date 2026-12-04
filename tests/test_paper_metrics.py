# 核对论文指标导出、归档输入和已发布的测试口径。

import json
import importlib.util
import re
import unittest
from pathlib import Path

from scripts.analysis import paper_metrics
from scripts import export_current_plot_metrics


class PaperMetricTests(unittest.TestCase):
    def test_weighted_incremental_uses_total_functions(self) -> None:
        projects = {
            "p1": {"incremental_compilation": {"compiled_functions": 1, "total_functions": 1}},
            "p2": {"incremental_compilation": {"compiled_functions": 0, "total_functions": 99}},
        }
        self.assertEqual(paper_metrics.weighted_incremental_from_projects(projects), 1.0)

    def test_weighted_ohos_fc_prefers_expected_tests(self) -> None:
        projects = {
            "p1": {"ohos_unit_tests": {"tests_passed": 3, "expected_tests": 5, "total_tests": 100}},
            "p2": {"ohos_unit_tests": {"tests_passed": 1, "expected_tests": 5, "total_tests": 100}},
        }
        self.assertEqual(
            paper_metrics.weighted_fc_from_projects(projects, "ohos_unit_tests", ohos=True),
            40.0,
        )

    def test_warning_total_ignores_failed_compile(self) -> None:
        self.assertIsNone(
            paper_metrics.warning_total(
                {"executed": True, "warning_count_total": 8, "compilation_succeeded": False},
                compile_ok=True,
            )
        )
        self.assertIsNone(
            paper_metrics.warning_total(
                {"executed": True, "warning_count_total": 8},
                compile_ok=False,
            )
        )

    def test_compare_metric_tables_reports_only_real_diffs(self) -> None:
        actual = {
            "rq1": {
                "MethodA": {"ICompRate": 87.85, "FC": 75.0},
            }
        }
        reference = {
            "rq1": {
                "MethodA": {"ICompRate": 87.85, "FC": 74.0},
            }
        }
        diffs = paper_metrics.compare_metric_tables(actual, reference)
        self.assertEqual(list(diffs.keys()), ["rq1"])
        self.assertEqual(list(diffs["rq1"].keys()), ["MethodA"])
        self.assertEqual(list(diffs["rq1"]["MethodA"].keys()), ["FC"])

    def test_render_markdown_tables_outputs_paper_style_sections(self) -> None:
        tables = {
            "rq1": {
                "columns": ["Method", "ICompRate", "FC", "Unsafe", "Clippy"],
                "rows": [{"Method": "M1", "ICompRate": "87.85", "FC": "75.00", "Unsafe": "32.15", "Clippy": "464.00"}],
            },
            "rq2": {
                "columns": ["Method", "ICompRate", "FC", "Unsafe", "Clippy"],
                "rows": [{"Method": "M2", "ICompRate": "62.96", "FC": "46.43", "Unsafe": "37.28", "Clippy": "136.44"}],
            },
            "rq3": {
                "columns": ["Config ID", "ICompRate", "FC", "AvgRepair"],
                "rows": [{"Config ID": "Base-1Shot", "ICompRate": "42.50", "FC": "100.00", "AvgRepair": "0.00"}],
            },
            "rq4": {
                "columns": ["Setting", "ICompRate", "FC", "AvgRepair"],
                "rows": [{"Setting": "Base KB only", "ICompRate": "41.28", "FC": "37.50", "AvgRepair": "1.55"}],
            },
        }
        text = export_current_plot_metrics.render_markdown_tables(tables)
        self.assertIn("## RQ1: OHOS test5", text)
        self.assertIn("## RQ2: test_module", text)
        self.assertIn("## RQ3: Ablation Study", text)
        self.assertIn("## RQ4: Knowledge Base Ablation", text)
        self.assertIn("| Method | ICompRate | FC | Unsafe | Clippy |", text)
        self.assertIn("| Config ID | ICompRate | FC | AvgRepair |", text)
        self.assertIn("| Base KB only | 41.28 | 37.50 | 1.55 |", text)

    def test_rq2_summary_metrics_ignores_projects_outside_current_rq2_set(self) -> None:
        report = {
            "projects": {
                "ht": {
                    "incremental_compilation": {"compiled_functions": 2, "total_functions": 2, "compile_rate": 1.0},
                    "c2r_test_result": {"tests_passed": 3, "total_tests": 3, "pass_rate": 1.0, "executed": True},
                    "unsafe_analysis": {"unsafe_total_ratio": 0.1, "code_lines": 10, "unsafe_total_lines": 1},
                    "cargo_clippy_result": {"executed": True, "warning_count_total": 5, "compilation_succeeded": True},
                    "cargo_check_passed": True,
                },
                "legacy_project": {
                    "incremental_compilation": {"compiled_functions": 0, "total_functions": 100, "compile_rate": 0.0},
                    "c2r_test_result": {"tests_passed": 0, "total_tests": 1, "pass_rate": 0.0, "executed": True},
                    "unsafe_analysis": {"unsafe_total_ratio": 0.9, "code_lines": 10, "unsafe_total_lines": 9},
                    "cargo_clippy_result": {"executed": True, "warning_count_total": 500, "compilation_succeeded": True},
                    "cargo_check_passed": True,
                },
            }
        }
        row = paper_metrics.rq2_summary_metrics(report)
        self.assertEqual(row["ICompRate"], 100.0)
        self.assertEqual(row["FC"], 100.0)
        self.assertEqual(row["Unsafe"], 10.0)
        self.assertEqual(row["Clippy"], 5.0)

    def test_reference_tables_default_to_repo_local_snapshot(self) -> None:
        self.assertEqual(
            export_current_plot_metrics.DEFAULT_REFERENCE_OUT_DIR,
            export_current_plot_metrics.REPO_ROOT / "data" / "paper_metric_exports" / "reference_tables",
        )

    def test_current_generated_json_matches_local_reference_tables(self) -> None:
        actual = export_current_plot_metrics.compute_actual_metrics(
            export_current_plot_metrics.DEFAULT_STRUCTURED_DIR
        )
        reference = export_current_plot_metrics.load_reference_metrics(
            export_current_plot_metrics.DEFAULT_REFERENCE_OUT_DIR
        )
        self.assertEqual(paper_metrics.compare_metric_tables(actual, reference), {})

    def test_alignment_summary_uses_repo_relative_paths(self) -> None:
        summary = export_current_plot_metrics.export_current_plot_metrics(
            reference_out_dir=export_current_plot_metrics.DEFAULT_REFERENCE_OUT_DIR,
            structured_json_dir=export_current_plot_metrics.DEFAULT_STRUCTURED_DIR,
            log_dir=export_current_plot_metrics.DEFAULT_LOG_DIR,
            rerun=False,
        )
        self.assertEqual(summary["repo_root"], ".")
        self.assertEqual(summary["reference_out_dir"], "data/paper_metric_exports/reference_tables")
        self.assertEqual(summary["structured_json_dir"], "data/paper_metric_exports/generated_structured_json")

    def test_rq2_build_scripts_use_repo_relative_include_paths(self) -> None:
        build_scripts = sorted(
            (export_current_plot_metrics.OSS8_ARCHIVE_JSON.parents[1] / "projects").glob("*/build.rs")
        )
        self.assertTrue(build_scripts)
        accessor_scripts = []
        for path in build_scripts:
            text = path.read_text(encoding="utf-8")
            if 'native/c2r_accessors.c' not in text:
                continue
            accessor_scripts.append(path)
            self.assertTrue((path.parent / "native" / "include").is_dir(), path)
            self.assertRegex(text, r'(?:include|join)\("native/include"\)', path)
        self.assertTrue(accessor_scripts)

    def test_paper_artifact_runtime_inputs_use_repo_relative_paths(self) -> None:
        repo_root = export_current_plot_metrics.REPO_ROOT
        artifact_roots = [
            repo_root / "data" / "paper_artifacts" / "deepseek_v4_pro_oss8_rq2_minimal",
            repo_root / "data" / "paper_artifacts" / "deepseek_v4_pro_ohos10_0613_harness_fixed_v2",
        ]
        forbidden_paths = ["/" + "data/" + "home/wangshb", "/" + "home/" + "wangshb"]
        checked_paths = []
        for artifact_root in artifact_roots:
            for project_dir in sorted((artifact_root / "projects").iterdir()):
                if not project_dir.is_dir():
                    continue
                for pattern in (
                    "Cargo.toml",
                    "build.rs",
                    "c2r_manifest.json",
                    "src/**/*.rs",
                    "native/**/*.c",
                    "native/**/*.h",
                ):
                    checked_paths.extend(project_dir.glob(pattern))
            checked_paths.extend((artifact_root / "scripts").rglob("*.py"))
            reproduce_script = artifact_root / "reproduce.sh"
            if reproduce_script.exists():
                checked_paths.append(reproduce_script)

        self.assertTrue(checked_paths)
        offenders = []
        for path in sorted(set(checked_paths)):
            text = path.read_text(encoding="utf-8")
            for forbidden_path in forbidden_paths:
                if forbidden_path in text:
                    offenders.append(str(path.relative_to(repo_root)))
                    break
        self.assertEqual(offenders, [])

    def test_rq2_active_test_inputs_match_oss8(self) -> None:
        repo_root = export_current_plot_metrics.REPO_ROOT
        test_root = repo_root / "data" / "test_module_rust_tests"
        manifest = json.loads((test_root / "manifest.json").read_text(encoding="utf-8"))
        targets = export_current_plot_metrics.OSS8_TEST_COUNTS
        self.assertEqual(manifest["target_counts"], targets)
        self.assertEqual(set(manifest["projects"]), targets.keys())
        for relative in ("test_module_rust_tests", "source_rq2_tests"):
            directories = {
                path.name
                for path in (repo_root / "data" / relative).iterdir()
                if path.is_dir() and not path.name.startswith("_")
            }
            self.assertEqual(directories, targets.keys())

    def test_c2rust_baseline_matches_verified_oss8_counts(self) -> None:
        repo = export_current_plot_metrics.REPO_ROOT
        evidence = export_current_plot_metrics.load_json(repo / "data/source_rq2_tests/c2rust_analysis.json")
        comparisons = export_current_plot_metrics.load_json(export_current_plot_metrics.METHOD_SUMMARY_JSON)
        c2rust = next(row for row in comparisons["summaries"]["OSS8"] if row["method"] == "C2Rust")
        benchmark = export_current_plot_metrics.OSS8_ARCHIVE_JSON.parents[1] / "tests/source_rq2_tests"
        for row in c2rust["projects"]:
            project = row["project"]
            with self.subTest(project=project):
                observed = evidence["projects"][project]["c2rust_test_results"]
                fixture = (benchmark / project / "c2r/test.rs").read_text(encoding="utf-8")
                cases = re.findall(r"#\[test\]\s*fn\s+(\w+)", fixture)
                self.assertTrue(observed["compilation_succeeded"])
                self.assertEqual(row["tests"]["num"], observed["tests_passed"])
                self.assertEqual(row["tests"]["den"], observed["total_tests"])
                self.assertEqual(len(cases), observed["total_tests"])
                self.assertEqual(observed["function_test_results"], dict.fromkeys(cases, "ok"))

    def test_revision_tables_keep_module_evidence(self) -> None:
        metrics = export_current_plot_metrics.compute_actual_metrics(
            export_current_plot_metrics.DEFAULT_STRUCTURED_DIR
        )
        self.assertEqual(metrics["rq1"]["RustPrint"]["RequiredUnsafe"], 3.12)
        self.assertEqual(metrics["rq2"]["RustPrint"]["TestPass"], 93.75)
        self.assertEqual(metrics["kb_transfer"]["Claude Code + KB"]["TestPass"], 83.92)
        adoption = metrics["adoption"]
        self.assertEqual(len(adoption), 11)
        self.assertEqual(adoption["Pooled"]["module_domain_reuse_rate"], 81.44)
        self.assertEqual(adoption["Pooled"]["mapped_functions"], 528)
        self.assertEqual(adoption["host"]["target_prompts"], 118)

    def test_archived_oss8_summary_uses_paper_macro_average(self) -> None:
        script_path = (
            Path(__file__).resolve().parents[1]
            / "data"
            / "paper_artifacts"
            / "deepseek_v4_pro_oss8_rq2_minimal"
            / "scripts"
            / "run_archived_oss8_metrics.py"
        )
        spec = importlib.util.spec_from_file_location("run_archived_oss8_metrics", script_path)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        project_a, project_b = module.PROJECTS[0], module.PROJECTS[1]
        rq2 = {"summary": {"tests_passed": 1, "total_tests": 2}, "projects": {}}
        incremental = {"incremental_compilation": {"compiled_functions": 2, "restored_functions": 2}, "projects": {}}
        unsafe_report = {"summary": {"total_lines": 100, "raw_unsafe_lines": 46, "required_unsafe_lines": 10}, "projects": {}}
        warnings = {"summary": {"rustc_warning_count": 3, "warning_count": 0, "warning_count_total": 3}, "projects": {}}
        for project in module.PROJECTS:
            rq2["projects"][project] = {"tests_passed": 0, "total_tests": 1, "pass_rate": 0.0}
            incremental["projects"][project] = {"compiled_functions": 1, "restored_functions": 1, "compile_rate": 1.0}
            unsafe_report["projects"][project] = {
                "total_lines": 1,
                "raw_unsafe_lines": 0,
                "raw_unsafe_ratio": 0.0,
                "required_unsafe_lines": 0,
                "required_unsafe_ratio": 0.0,
            }
            warnings["projects"][project] = {"rustc_warning_count": 0, "warning_count": 0, "warning_count_total": 0}
        rq2["projects"][project_a] = {"tests_passed": 1, "total_tests": 1, "pass_rate": 1.0}
        unsafe_report["projects"][project_a] = {
            "total_lines": 10,
            "raw_unsafe_lines": 1,
            "raw_unsafe_ratio": 0.1,
            "required_unsafe_lines": 1,
            "required_unsafe_ratio": 0.1,
        }
        unsafe_report["projects"][project_b] = {
            "total_lines": 90,
            "raw_unsafe_lines": 45,
            "raw_unsafe_ratio": 0.5,
            "required_unsafe_lines": 9,
            "required_unsafe_ratio": 0.1,
        }

        summary = module._make_summary(rq2, incremental, unsafe_report, warnings)

        self.assertEqual(summary["summary"]["metric_policy"], "paper_macro_project_average")
        self.assertLess(summary["summary"]["unsafe"]["raw_unsafe_ratio"], 0.46)
        self.assertEqual(summary["summary"]["unsafe"]["micro_raw_unsafe_ratio"], 0.46)
        markdown = module._render_summary_markdown(summary)
        self.assertIn("| **Paper macro average** | 100.00% | 12.50% | 3 | 7.50% | 2.50% |", markdown)
        self.assertNotIn("| **Total** |", markdown)


if __name__ == "__main__":
    unittest.main()
