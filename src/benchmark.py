"""Benchmarking system for counter performance evaluation."""

import json
import time
import tracemalloc
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

import pandas as pd

from src.counters.base import BaseCounter
from src.counters.exact import ExactCounter
from src.counters.probability import ProbabilityCounter
from src.counters.space_saving import SpaceSavingCounter
from src.utils import calculate_error_metrics, top_k_precision_recall


@dataclass
class BenchmarkResult:
    """Result of a single benchmark run."""

    counter_type: str
    iteration: int
    runtime_seconds: float
    memory_peak_mb: float
    memory_current_mb: float
    total_items: int
    error_metrics: dict[str, Any] | None = None
    top_k_metrics: dict[str, float] | None = None
    k_value: int | None = None  # For Space-Saving counter
    seed: int | None = None  # For Probability counter


def run_benchmark(
    counter: BaseCounter,
    items: list[str],
    counter_type: str,
    iteration: int = 0,
    exact_counter: ExactCounter | None = None,
    top_k: int | None = None,
    seed: int | None = None,
) -> BenchmarkResult:
    """Run a benchmark for a counter.

    Args:
        counter: The counter to benchmark
        items: List of items to process
        counter_type: Type identifier for the counter
        iteration: Iteration number (for multiple runs)
        exact_counter: Exact counter for comparison (optional)
        top_k: K value for top-K comparison (optional)
        seed: Random seed used (for probability counter)

    Returns:
        BenchmarkResult with timing, memory, and error metrics
    """
    # Start memory tracking
    tracemalloc.start()

    # Time the processing
    start_time = time.perf_counter()
    for item in items:
        counter.update(item)
    end_time = time.perf_counter()

    # Get memory usage
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    runtime = end_time - start_time
    memory_peak_mb = peak / (1024 * 1024)
    memory_current_mb = current / (1024 * 1024)

    # Calculate error metrics if exact counter is provided
    error_metrics = None
    top_k_metrics = None

    if exact_counter is not None:
        exact_counts = exact_counter.get_all_counts()
        estimated_counts = counter.get_all_counts()
        error_metrics = calculate_error_metrics(exact_counts, estimated_counts)

        if top_k is not None:
            exact_top_k = exact_counter.get_top_k(top_k)
            estimated_top_k = counter.get_top_k(top_k)
            top_k_metrics = top_k_precision_recall(exact_top_k, estimated_top_k)

    # Get k_value for Space-Saving counter
    k_value = None
    if isinstance(counter, SpaceSavingCounter):
        k_value = counter.capacity

    result = BenchmarkResult(
        counter_type=counter_type,
        iteration=iteration,
        runtime_seconds=runtime,
        memory_peak_mb=memory_peak_mb,
        memory_current_mb=memory_current_mb,
        total_items=len(items),
        error_metrics=error_metrics,
        top_k_metrics=top_k_metrics,
        k_value=k_value,
        seed=seed,
    )

    return result


def run_multiple_benchmarks(
    counter_class: type[BaseCounter],
    items: list[str],
    counter_type: str,
    iterations: int,
    exact_counter: ExactCounter | None = None,
    top_k: int | None = None,
    **counter_kwargs: Any,
) -> list[BenchmarkResult]:
    """Run multiple benchmark iterations.

    Args:
        counter_class: Counter class to instantiate
        items: List of items to process
        counter_type: Type identifier for the counter
        iterations: Number of iterations to run
        exact_counter: Exact counter for comparison
        top_k: K value for top-K comparison
        **counter_kwargs: Additional arguments to pass to counter constructor

    Returns:
        List of BenchmarkResult objects
    """
    results: list[BenchmarkResult] = []

    for i in range(iterations):
        # Create a new counter instance for each iteration
        if counter_class == ProbabilityCounter:
            # Use iteration as seed for reproducibility
            counter = counter_class(seed=i, **counter_kwargs)
            seed = i
        else:
            counter = counter_class(**counter_kwargs)
            seed = None

        result = run_benchmark(
            counter=counter,
            items=items,
            counter_type=counter_type,
            iteration=i,
            exact_counter=exact_counter,
            top_k=top_k,
            seed=seed,
        )
        results.append(result)

    return results


def save_results_json(results: list[BenchmarkResult], file_path: str) -> None:
    """Save benchmark results to JSON file.

    Args:
        results: List of benchmark results
        file_path: Path to save JSON file
    """
    # Convert to list of dicts, handling nested structures
    data = [asdict(result) for result in results]

    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)


def save_results_csv(results: list[BenchmarkResult], file_path: str) -> None:
    """Save benchmark results to CSV file.

    Args:
        results: List of benchmark results
        file_path: Path to save CSV file
    """
    # Flatten the results for CSV
    rows: list[dict[str, Any]] = []

    for result in results:
        row: dict[str, Any] = {
            "counter_type": result.counter_type,
            "iteration": result.iteration,
            "runtime_seconds": result.runtime_seconds,
            "memory_peak_mb": result.memory_peak_mb,
            "memory_current_mb": result.memory_current_mb,
            "total_items": result.total_items,
            "k_value": result.k_value,
            "seed": result.seed,
        }

        # Add error metrics if available
        if result.error_metrics:
            row["mean_absolute_error"] = result.error_metrics.get(
                "mean_absolute_error", None
            )
            row["max_absolute_error"] = result.error_metrics.get(
                "max_absolute_error", None
            )
            row["min_absolute_error"] = result.error_metrics.get(
                "min_absolute_error", None
            )
            row["mean_relative_error"] = result.error_metrics.get(
                "mean_relative_error", None
            )
            row["max_relative_error"] = result.error_metrics.get(
                "max_relative_error", None
            )
            row["min_relative_error"] = result.error_metrics.get(
                "min_relative_error", None
            )

        # Add top-K metrics if available
        if result.top_k_metrics:
            row["precision"] = result.top_k_metrics.get("precision", None)
            row["recall"] = result.top_k_metrics.get("recall", None)

        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(file_path, index=False)


def load_results_json(file_path: str) -> list[dict[str, Any]]:
    """Load benchmark results from JSON file.

    Args:
        file_path: Path to JSON file

    Returns:
        List of result dictionaries
    """
    with open(file_path, "r") as f:
        return json.load(f)

