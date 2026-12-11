# His2Trans

His2Trans is a knowledge-guided agentic framework for project-level C-to-Rust migration. It extracts a build-locked Rust ABI scaffold from the target C build database, translates function bodies in bottom-up dependency order using dual-granularity historical migration precedents, and refines the assembled crate through test-free compilation, source-aligned semantic, and `unsafe`-scope audit gates.

This repository provides the full framework implementation, the distilled bilingual knowledge base (`framework/workspace/rag/`), and the paper-aligned artifacts and scripts needed to reproduce the reported metrics.

## Repository Layout

- `framework/`: end-to-end C-to-Rust migration pipeline (`framework/batch_test_staged.sh`), knowledge-base indexing/retrieval (`framework/workspace/rag/`), and Stage-3 crate refinement (`framework/scripts/agentic_repair/post_repair_agent.py`).
- `data/ohos/`: production OpenHarmony headers (`ohos_root_min/`), source-module bundles, and isolated held-out evaluation tests (`upstream_eval_tests/`, excluded from all migration prompts and agent workspaces).
- `data/test_module_rust_tests/` & `data/source_rq2_tests/`: test harnesses for the standalone open-source C projects (`OSS8`).
- `data/paper_artifacts/`: final translated Rust crates, metric evaluation scripts, and verified evaluation outputs for `OHOS10` and `OSS8`.
- `data/paper_metric_exports/`: paper-aligned CSV, JSON, and Markdown metric summaries.
- `scripts/export_current_plot_metrics.py`: deterministic exporter that verifies and regenerates all paper summary tables from shipped artifacts.
- `tests/`: unit tests for metric computation and taxonomy helpers.

## Paper-Aligned Results

All dataset-level scores in the paper are unweighted project-level macro averages under unified blind test isolation (`DeepSeek V4 Pro` backbone for all online LLM methods).

| Dataset | Incremental compilation | Test pass rate | Unsafe ratio | Required unsafe ratio |
|---|---:|---:|---:|---:|
| OpenHarmony 10 modules (`OHOS10`) | 100.00% | 94.92% | 16.35% | 8.48% |
| Open-source 8 projects (`OSS8`) | 100.00% | 100.00% | 8.59% | 2.94% |

### RustPrint baseline results

| Dataset | Incremental compilation | Test pass rate | Unsafe ratio | Required unsafe ratio |
|---|---:|---:|---:|---:|
| OpenHarmony 10 modules (`OHOS10`) | 80.00% | 40.25% | 6.19% | 3.12% |
| Open-source 8 projects (`OSS8`) | 100.00% | 93.75% | 0.00% | 0.00% |

### Pipeline stage ablation on OHOS10 (Table 7)

| Pipeline stage | Incremental compilation | Test pass rate | Unsafe ratio | Required unsafe | Avoidable scope |
|---|---:|---:|---:|---:|---:|
| Stage 2: Knowledge-guided translation (w/o repair) | 95.82% | 39.29% | 15.95% | 7.19% | 8.76% |
| + Per-function compiler repair (up to 5 rounds) | 100.00% | 94.92% | 22.52% | 9.83% | 12.69% |
| + Stage 3 crate refinement (Full His2Trans) | 100.00% | 94.92% | 16.35% | 8.48% | 7.87% |

### Controlled knowledge-base transfer on OHOS10 (Table 8)

| Setting | Full-pass modules | Incremental compilation | Test pass rate | Unsafe ratio |
|---|---:|---:|---:|---:|
| Claude Code-only (w/o KB) | 5 / 10 | 100.00% | 80.08% | 33.67% |
| Claude Code + KB (portable `Skill`) | 7 / 10 | 100.00% | 83.92% | 32.05% |
| His2Trans (Full Framework) | 8 / 10 | 100.00% | 94.92% | 16.35% |

Table 9 reports OHOS10 knowledge delivery and experience adoption across 632 active Stage-2 target prompts: retrieved historical knowledge guided 530 prompts (83.86%, with 505 interface-mapping prompts and 398 fragment-pattern prompts), reaching 49.24% (260/528) Module-Level Structural Reuse and 81.44% (430/528) Module-Level Domain Reuse.

## Two-Tier Reproducibility Guide

We organize artifact reproduction into two tiers so reviewers can either audit all crate metrics and standalone tests rapidly on a standard Linux machine (Tier 1) or re-execute live C/C++ GoogleTest static linkage and full LLM migration pipelines (Tier 2).

### Tier 1: Fast Artifact Metric & Standalone Test Replay

1. **Regenerate and verify all paper summary tables**:

```bash
python3 scripts/export_current_plot_metrics.py
```

This verifies consistency across `data/paper_metric_exports/source_summaries/` and regenerates `data/paper_metric_exports/current_plot_metrics_alignment.{json,md}`, `reference_tables/*.csv`, and `generated_structured_json/*.json`.

2. **Recompute `OHOS10` incremental compilation and `unsafe` breakdown from final Rust crates** (reusing archived verified GoogleTest logs by default via `--skip-gtest`):

```bash
python3 data/paper_artifacts/deepseek_v4_pro_ohos10_0613_harness_fixed_v2/scripts/run_archived_ohos_metrics.py \
  --output-dir /tmp/his2trans_ohos10_metrics
```

3. **Rerun `OSS8` Rust unit tests, incremental compilation, and `unsafe` analysis end-to-end**:

```bash
bash data/paper_artifacts/deepseek_v4_pro_oss8_rq2_minimal/reproduce.sh \
  /tmp/his2trans_oss8_metrics
```

### Tier 2: Live `OHOS10` C/C++ GoogleTest Linkage & Full Pipeline Execution

1. **Live `OHOS10` C/C++ GoogleTest static-linkage execution (`--run-gtest`)**:
   Pass `--run-gtest` to compile and link the upstream C/C++ GoogleTest suites (`OHOS_TEST_ROOT`, defaulting to `data/ohos/upstream_eval_tests`) statically against each archived Rust `staticlib` using the production header tree (`OHOS_ROOT`, defaulting to `data/ohos/ohos_root_min`):

```bash
OHOS_ROOT="$(pwd)/data/ohos/ohos_root_min" \
OHOS_TEST_ROOT="$(pwd)/data/ohos/upstream_eval_tests" \
python3 data/paper_artifacts/deepseek_v4_pro_ohos10_0613_harness_fixed_v2/scripts/run_archived_ohos_metrics.py \
  --run-gtest \
  --output-dir /tmp/his2trans_ohos10_live_gtest
```

2. **Full paper-configured His2Trans migration run (Stage 2 RAG + Stage 3 multi-channel refinement)**:
   In paper experiments, `batch_test_staged.sh` runs with two-stage retrieval enabled (`--run-rag true --rag-topk 5`), up to 5 per-function compiler repair rounds (`--max-repair 5`, C2Rust fallback disabled), and Stage-3 refinement enabled (`--agentic-post-repair --post-repair-max-rounds 50`). Inside `post_repair_agent.py`, the three active paper gates are whole-crate compilation (`cargo` / `ohos_rustc`), `semantic_audit` (source-aligned C-vs-Rust ledger audit without evaluation tests), and `unsafe_scope_gate` (`CLIPPY_GATE_ENABLED` and standalone `BODY_COMPLETENESS_GATE_ENABLED` remain `False` because residual stubs and semantic omissions are checked jointly by `semantic_audit` and compilation):

```bash
cd framework
bash batch_test_staged.sh \
  --layered --incremental --use-libclang \
  --run-rag true --rag-topk 5 \
  --max-repair 5 \
  --agentic-post-repair --post-repair-max-rounds 50 \
  --suite ohos \
  --only osal__0bc4f21396ad \
  --run-dir paper_cfg_osal
```

3. **Lightweight smoke run without RAG** (quick environment sanity check):

```bash
cd framework
bash batch_test_staged.sh \
  --layered --incremental --max-repair 1 \
  --max-parallel 1 --max-parallel-workers 1 \
  --run-rag false --skip-learned-kb --use-libclang \
  --suite ohos \
  --only osal__0bc4f21396ad \
  --run-dir smoke_api
```

Outputs are written to `framework/translation_outputs/<run-dir>/`.

## Environment Setup

The paper experiments ran on Ubuntu 22.04 Linux with Clang 14.0.0, Rust `1.94.0-nightly`, and Python 3.11 (`c2r_frame` Conda environment; Python 3.10+ supported).

```bash
bash framework/setup_conda_env.sh
export CONDA_OVERRIDE_CUDA=
export CONDA_NO_PLUGINS=true
conda activate c2r_frame
export NLTK_DATA="$(pwd)/framework/data/nltk_data"
```

Configure the LLM endpoint before running online translation:

```bash
export RUSTUP_TOOLCHAIN=nightly
export USE_VLLM=false
export EXTERNAL_API_BASE_URL="https://api.deepseek.com/beta"
export EXTERNAL_API_MODEL="deepseek-v4-pro"
export EXTERNAL_API_KEY="YOUR_KEY"
export USE_PREPROCESSING=false
export HF_HOME="$(pwd)/framework/data/my-huggingface"
export TRANSFORMERS_CACHE="$HF_HOME"
export HF_HUB_CACHE="$HF_HOME/hub"
```

## Development Checks

Run the unit tests and syntax checks:

```bash
python3 -m pytest -q tests
python3 -m py_compile \
  scripts/export_current_plot_metrics.py \
  framework/*.py \
  framework/generate/*.py \
  framework/scripts/*.py \
  framework/scripts/agentic_repair/*.py
```
