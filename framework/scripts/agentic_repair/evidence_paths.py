# 定义 Stage-3 action 与原始源码取证共用的测试路径规则。

import re
from pathlib import Path


TEST_DIR_NAMES = (
    "test",
    "tests",
    "unittest",
    "unittests",
    "moduletest",
    "fuzztest",
    "upstream_eval_tests",
    "source_rq2_tests",
    "test_module_rust_tests",
    "rust_tests",
)
TEST_SEARCH_GLOBS = tuple(f"!**/{name}/**" for name in TEST_DIR_NAMES) + ("!**/*_test.*", "!**/test_*.*")
TEST_SUFFIXES = {".c", ".cc", ".cpp", ".cxx", ".h", ".rs"}
TEST_PREFIX_SUFFIXES = {".c", ".cpp", ".rs"}
EXAMPLE_DIR_NAMES = {"example", "examples", "sample", "samples", "benchmark", "benchmarks"}


def is_test_path(path: Path) -> bool:
    """识别约定的测试目录和 C/C++、Rust 测试文件名。"""
    if any(part.lower() in TEST_DIR_NAMES for part in path.parts):
        return True
    stem = path.stem.lower()
    suffix = path.suffix.lower()
    return (stem.endswith("_test") and suffix in TEST_SUFFIXES) or (
        stem.startswith("test_") and suffix in TEST_PREFIX_SUFFIXES
    )


def is_test_or_example_path(path: Path) -> bool:
    """识别需要从原始源码证据中排除的测试与示例。"""
    if is_test_path(path) or any(part.lower() in EXAMPLE_DIR_NAMES for part in path.parts):
        return True
    tokens = set(re.split(r"[_\-.]", path.stem.lower()))
    return bool(tokens & {"test", "unittest", "example", "sample", "bench", "benchmark"})
