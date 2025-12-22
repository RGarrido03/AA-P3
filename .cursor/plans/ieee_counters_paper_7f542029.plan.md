---
name: IEEE Counters Paper
overview: Create a complete IEEE-format academic paper analyzing exact, probabilistic (1/8), and Space-Saving counter algorithms for frequent item identification in data streams, using the Amazon Prime dataset and existing benchmark results.
todos:
  - id: abstract-keywords
    content: Write abstract and keywords in main.tex
    status: pending
  - id: introduction
    content: Write introduction section with motivation and paper structure
    status: pending
  - id: problem
    content: Write problem definition with dataset description and metrics
    status: pending
  - id: algo-exact
    content: Document exact counter algorithm with complexity analysis
    status: pending
  - id: algo-prob
    content: Document probability counter with pseudocode and theory
    status: pending
  - id: algo-space
    content: Document Space-Saving algorithm with pseudocode and error bounds
    status: pending
  - id: methodology
    content: Write methodology section with experimental setup
    status: pending
  - id: results
    content: Create tables and include figures from benchmark results
    status: pending
  - id: discussion
    content: Write analysis discussing algorithm behaviors and trade-offs
    status: pending
  - id: conclusion
    content: Write conclusion with recommendations and future work
    status: pending
  - id: references
    content: Add bibliography entries for citations
    status: pending
---

# IEEE Paper: Analysis of Counting Algorithms for Frequent Item Identification

## Overview

Write a max 10-page IEEE paper comparing three counting algorithms tested on the Amazon Prime Movies dataset (`release_year` attribute with 9,668 items). The paper will use the existing structure at [`docs/`](docs/) and include generated plots from [`plots/`](plots/).---

## Paper Structure and Content

### 1. Abstract and Keywords

Write a concise abstract covering:

- Problem: Identifying frequent items in datasets with limited resources
- Methods: Exact counter (baseline), Fixed Probability counter (p=1/8), Space-Saving algorithm
- Key findings from benchmark results
- Keywords: frequent items, approximate counting, Space-Saving, probabilistic counters, data streams

### 2. Introduction ([`chapters/introduction.tex`](docs/chapters/introduction.tex))

- Motivation for approximate counting (memory constraints, real-time processing)
- The trade-off between accuracy and computational resources
- Brief overview of the three approaches
- Paper structure outline

### 3. Problem Definition ([`chapters/problem.tex`](docs/chapters/problem.tex))

- Formal definition of the frequent items problem
- Dataset description: Amazon Prime (9,668 items, `release_year` attribute)
- Evaluation metrics: absolute error, relative error, precision/recall for top-k

### 4. Algorithms Section ([`chapters/algorithms/`](docs/chapters/algorithms/))

**4.1 Exact Counter** ([`exact.tex`](docs/chapters/algorithms/exact.tex))

- Simple hash table implementation
- O(1) update, O(n) space complexity
- Reference from [`src/counters/exact.py`](src/counters/exact.py)

**4.2 Probabilistic Counter** ([`probabilistic.tex`](docs/chapters/algorithms/probabilistic.tex))

- Fixed probability p = 1/8 (scales estimates by 8)
- Expected value properties, variance analysis
- Trade-off: memory savings vs accuracy
- Reference from [`src/counters/probability.py`](src/counters/probability.py)

**4.3 Space-Saving Counter** ([`space-saving.tex`](docs/chapters/algorithms/space-saving.tex))

- Algorithm description based on teacher notes and paper ([`2112.03462v2.pdf`](2112.03462v2.pdf))
- Key properties: k counters, replacement of minimum count
- Error bounds: true count of uncounted items is between 0 and epsilon x n
- Reference from [`src/counters/space_saving.py`](src/counters/space_saving.py)

### 5. Methodology ([`chapters/methodology.tex`](docs/chapters/methodology.tex))

- Experimental setup (10 iterations for probabilistic counters, k=5,10,15,20 for Space-Saving)
- Metrics collected: runtime, memory, error statistics
- Comparison approach: against exact counter as ground truth

### 6. Experimental Results ([`chapters/results.tex`](docs/chapters/results.tex))

**Tables to generate from benchmark data:**| Algorithm | Mean Abs Error | Max Abs Error | Mean Rel Error | Runtime (ms) | Memory (MB) |

|-----------|---------------|---------------|----------------|--------------|-------------|

| Probability | 15.53 | 185 | 0.51 | 3.4 | 0.37 |

| Space-Saving k=5 | 144.6 | 1853 | 2.32 | 15.1 | 0.37 |

| Space-Saving k=10 | 100.1 | 848 | 2.16 | 12.2 | 0.37 |

| Space-Saving k=15 | 70.0 | 485 | 1.69 | 11.6 | 0.37 |

| Space-Saving k=20 | 51.5 | 303 | 1.49 | 10.8 | 0.37 |**Top-K Precision/Recall Table:**| k | Precision | Recall |

|---|-----------|--------|

| 5 | 0.40 | 0.40 |

| 10 | 0.50 | 0.50 |

| 15 | 0.67 | 0.67 |

| 20 | 0.60 | 0.60 |**Plots to include (select most informative):**

- `error_statistics.pdf` - Overall error comparison
- `topk_precision_recall_vs_k.pdf` - Space-Saving effectiveness
- `space_saving_k_sensitivity.pdf` - Impact of k parameter
- `performance_runtime.pdf` and `performance_memory.pdf`
- `error_cdf_relative.pdf` or `error_cdf_absolute.pdf`
- `comparison_heatmap.pdf` - Overview comparison

### 7. Discussion ([`chapters/discussion.tex`](docs/chapters/discussion.tex))

**Probability Counter Analysis:**

- Consistent variance across iterations (stochastic nature)
- Mean relative error ~50% is significant but predictable
- Lower computational overhead than Space-Saving

**Space-Saving Algorithm Analysis:**

- Deterministic results (identical across iterations) - key insight
- Error decreases as k increases (inversely proportional)
- The algorithm correctly identifies more frequent items as k grows
- Precision/recall peaks at k=15 (0.67) then drops to 0.60 at k=20
- Large errors occur for low-frequency items replaced early

**Trade-offs:**

- Probability counter: lower error, higher variance, simpler
- Space-Saving: designed for top-k identification, not individual counts

### 8. Conclusion ([`chapters/conclusion.tex`](docs/chapters/conclusion.tex))

- Summary of findings
- Probability counter better for general counting with acceptable error
- Space-Saving better for identifying the most frequent items
- Recommendations based on use case
- Future work suggestions

### 9. References ([`references.bib`](docs/references.bib))

Add citations for:

- Space-Saving algorithm original paper (Metwally et al.)
- The provided paper reference (2112.03462v2.pdf)
- Probabilistic counting techniques
- Dataset source (Kaggle)

---

## Key Insights to Highlight

1. **Space-Saving is deterministic**: Identical results across all iterations (unlike probabilistic counter)
2. **Error behavior**: Space-Saving has high error for individual items but correctly identifies top-k
3. **k parameter sensitivity**: Optimal k depends on dataset characteristics; k=15 showed best precision/recall
4. **Memory is constant**: All methods use ~0.37 MB regardless of approach
5. **Runtime trade-off**: Probability ~3ms vs Space-Saving ~11-15ms

---

## Files to Modify

| File | Action |

|------|--------|

| [`docs/main.tex`](docs/main.tex) | Update abstract, keywords |

| [`docs/chapters/introduction.tex`](docs/chapters/introduction.tex) | Write full introduction |

| [`docs/chapters/problem.tex`](docs/chapters/problem.tex) | Define problem and dataset |

| [`docs/chapters/algorithms/exact.tex`](docs/chapters/algorithms/exact.tex) | Describe exact counter |

| [`docs/chapters/algorithms/probabilistic.tex`](docs/chapters/algorithms/probabilistic.tex) | Describe prob counter with pseudocode |

| [`docs/chapters/algorithms/space-saving.tex`](docs/chapters/algorithms/space-saving.tex) | Describe algorithm with pseudocode |

| [`docs/chapters/methodology.tex`](docs/chapters/methodology.tex) | Experimental setup |

| [`docs/chapters/results.tex`](docs/chapters/results.tex) | Tables, figures, data presentation |

| [`docs/chapters/discussion.tex`](docs/chapters/discussion.tex) | Analysis and interpretation |

| [`docs/chapters/conclusion.tex`](docs/chapters/conclusion.tex) | Summary and future work |