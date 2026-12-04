# Current Paper Metrics Alignment

Macro project average for method and ablation tables unless a row explicitly reports micro evidence.

## Key Number Checks

- RQ1 Ours ICompRate: 100.00
- RQ1 Ours TestPass: 94.92
- RQ1 Ours Unsafe: 16.35
- RQ1 Ours RequiredUnsafe: 8.48
- RQ1 Claude Code ICompRate: 100.00
- RQ1 Claude Code TestPass: 80.08
- RQ1 Claude Code Unsafe: 33.67
- RQ1 Claude Code RequiredUnsafe: 14.00
- RQ1 RustPrint ICompRate: 80.00
- RQ1 RustPrint TestPass: 40.25
- RQ1 RustPrint Unsafe: 6.19
- RQ1 RustPrint RequiredUnsafe: 3.12
- RQ1 C2Rust ICompRate: 99.58
- RQ1 C2Rust TestPass: 67.50
- RQ1 C2Rust Unsafe: 58.11
- RQ1 C2Rust RequiredUnsafe: 13.82
- RQ1 C2SaferRust ICompRate: 79.99
- RQ1 C2SaferRust TestPass: 40.92
- RQ1 C2SaferRust Unsafe: 27.63
- RQ1 C2SaferRust RequiredUnsafe: 8.54
- RQ1 EvoC2Rust ICompRate: 0.00
- RQ1 EvoC2Rust TestPass: 0.00
- RQ1 EvoC2Rust Unsafe: 1.16
- RQ1 EvoC2Rust RequiredUnsafe: 0.28
- RQ1 Tymcrat ICompRate: 9.09
- RQ1 Tymcrat TestPass: 0.00
- RQ1 Tymcrat Unsafe: 38.03
- RQ1 Tymcrat RequiredUnsafe: 17.73
- RQ2 Ours ICompRate: 100.00
- RQ2 Ours TestPass: 100.00
- RQ2 Ours Unsafe: 8.59
- RQ2 Ours RequiredUnsafe: 2.94
- RQ2 Claude Code ICompRate: 100.00
- RQ2 Claude Code TestPass: 100.00
- RQ2 Claude Code Unsafe: 4.04
- RQ2 Claude Code RequiredUnsafe: 1.84
- RQ2 RustPrint ICompRate: 100.00
- RQ2 RustPrint TestPass: 93.75
- RQ2 RustPrint Unsafe: 0.00
- RQ2 RustPrint RequiredUnsafe: 0.00
- RQ2 C2Rust ICompRate: 100.00
- RQ2 C2Rust TestPass: 100.00
- RQ2 C2Rust Unsafe: 42.88
- RQ2 C2Rust RequiredUnsafe: 21.55
- RQ2 C2SaferRust ICompRate: 100.00
- RQ2 C2SaferRust TestPass: 46.88
- RQ2 C2SaferRust Unsafe: 24.19
- RQ2 C2SaferRust RequiredUnsafe: 10.08
- RQ2 EvoC2Rust ICompRate: 22.30
- RQ2 EvoC2Rust TestPass: 12.50
- RQ2 EvoC2Rust Unsafe: 1.33
- RQ2 EvoC2Rust RequiredUnsafe: 0.31
- RQ2 Tymcrat ICompRate: 49.14
- RQ2 Tymcrat TestPass: 0.00
- RQ2 Tymcrat Unsafe: 17.29
- RQ2 Tymcrat RequiredUnsafe: 11.27
- RQ3 A1 ICompRate: 95.82
- RQ3 A1 TestPass: 39.29
- RQ3 A1 Unsafe: 15.95
- RQ3 A1 RequiredUnsafe: 7.19
- RQ3 A2 ICompRate: 100.00
- RQ3 A2 TestPass: 94.92
- RQ3 A2 Unsafe: 22.52
- RQ3 A2 RequiredUnsafe: 9.83
- RQ3 A3 ICompRate: 100.00
- RQ3 A3 TestPass: 94.92
- RQ3 A3 Unsafe: 16.35
- RQ3 A3 RequiredUnsafe: 8.48
- Table 8 Claude Code-only ICompRate: 100.00
- Table 8 Claude Code-only TestPass: 80.08
- Table 8 Claude Code-only Unsafe: 33.67
- Table 8 Claude Code + KB ICompRate: 100.00
- Table 8 Claude Code + KB TestPass: 83.92
- Table 8 Claude Code + KB Unsafe: 32.05
- Table 8 His2Trans ICompRate: 100.00
- Table 8 His2Trans TestPass: 94.92
- Table 8 His2Trans Unsafe: 16.35
- Table 9 target_prompts: 632
- Table 9 knowledge_guided_prompts: 530
- Table 9 interface_prompts: 505
- Table 9 fragment_prompts: 398
- Table 9 mapped_functions: 528
- Table 9 module_structural_reuse: 260
- Table 9 module_domain_reuse: 430
- Table 9 knowledge_guided_prompts_rate: 83.86
- Table 9 module_structural_reuse_rate: 49.24
- Table 9 module_domain_reuse_rate: 81.44

## RQ1: OpenHarmony Module Dataset

| Method | ICompRate | TestPass | Unsafe | RequiredUnsafe |
| --- | ---: | ---: | ---: | ---: |
| Ours | 100.00 | 94.92 | 16.35 | 8.48 |
| Claude Code | 100.00 | 80.08 | 33.67 | 14.00 |
| RustPrint | 80.00 | 40.25 | 6.19 | 3.12 |
| C2Rust | 99.58 | 67.50 | 58.11 | 13.82 |
| C2SaferRust | 79.99 | 40.92 | 27.63 | 8.54 |
| EvoC2Rust | 0.00 | 0.00 | 1.16 | 0.28 |
| Tymcrat | 9.09 | 0.00 | 38.03 | 17.73 |

## RQ2: Open-Source Project Dataset

| Method | ICompRate | TestPass | Unsafe | RequiredUnsafe |
| --- | ---: | ---: | ---: | ---: |
| Ours | 100.00 | 100.00 | 8.59 | 2.94 |
| Claude Code | 100.00 | 100.00 | 4.04 | 1.84 |
| RustPrint | 100.00 | 93.75 | 0.00 | 0.00 |
| C2Rust | 100.00 | 100.00 | 42.88 | 21.55 |
| C2SaferRust | 100.00 | 46.88 | 24.19 | 10.08 |
| EvoC2Rust | 22.30 | 12.50 | 1.33 | 0.31 |
| Tymcrat | 49.14 | 0.00 | 17.29 | 11.27 |

## RQ3: Ablation Study

| Group | Setting | ICompRate | TestPass | Unsafe | RequiredUnsafe |
| --- | ---: | ---: | ---: | ---: | ---: |
| A1 | initial function translation | 95.82 | 39.29 | 15.95 | 7.19 |
| A2 | A1 + compiler-driven per-function repair | 100.00 | 94.92 | 22.52 | 9.83 |
| A3 | A2 + post-repair agent | 100.00 | 94.92 | 16.35 | 8.48 |

## RQ4: Historical Knowledge Reuse Cases

| Case | Boundary | Evidence | PaperSection |
| --- | ---: | ---: | ---: |
| manager | HDF service event notification | His2Trans preserves the system-visible event path and cleanup logic. | RQ4 Historical Knowledge Reuse Analysis |
| shared_12 | HDF SBuf wire-format serialization | His2Trans preserves external HdfSbufRead*/Write* calls and passes 15/15 tests. | RQ4 Historical Knowledge Reuse Analysis |

## Table 8. OHOS10 Knowledge Base Transfer

| Method | ICompRate | TestPass | Unsafe |
| --- | ---: | ---: | ---: |
| Claude Code-only | 100.00 | 80.08 | 33.67 |
| Claude Code + KB | 100.00 | 83.92 | 32.05 |
| His2Trans | 100.00 | 94.92 | 16.35 |

## Table 9. OHOS10 Knowledge Delivery and Adoption

| Module | target_prompts | knowledge_guided_prompts | interface_prompts | fragment_prompts | mapped_functions | module_structural_reuse | module_domain_reuse | knowledge_guided_prompts_rate | module_structural_reuse_rate | module_domain_reuse_rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| host | 118 | 89 | 82 | 71 | 89 | 32 | 69 |  |  |  |
| appverify_lite | 163 | 147 | 134 | 114 | 146 | 89 | 127 |  |  |  |
| manager | 82 | 65 | 65 | 44 | 64 | 19 | 50 |  |  |  |
| shared_541 | 26 | 20 | 18 | 9 | 20 | 3 | 8 |  |  |  |
| posix | 31 | 28 | 28 | 16 | 28 | 14 | 24 |  |  |  |
| common | 84 | 71 | 70 | 52 | 71 | 34 | 55 |  |  |  |
| core | 67 | 55 | 55 | 51 | 55 | 40 | 53 |  |  |  |
| shared_12 | 7 | 7 | 7 | 6 | 7 | 3 | 4 |  |  |  |
| osal | 7 | 7 | 6 | 6 | 7 | 1 | 6 |  |  |  |
| sapm | 47 | 41 | 40 | 29 | 41 | 25 | 34 |  |  |  |
| Pooled | 632 | 530 | 505 | 398 | 528 | 260 | 430 | 83.86 | 49.24 | 81.44 |
