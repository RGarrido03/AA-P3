"""Plotting module for visualizing benchmark results."""

import json
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from src.benchmark import load_results_json


def plot_error_distribution(
    results: list[dict[str, Any]],
    output_path: str,
    error_type: str = "absolute",
) -> None:
    """Plot error distribution histogram.

    Args:
        results: List of benchmark result dictionaries
        output_path: Path to save the plot
        error_type: Type of error ('absolute' or 'relative')
    """
    errors: list[float] = []

    for result in results:
        if result.get("error_metrics"):
            error_key = (
                "absolute_errors" if error_type == "absolute" else "relative_errors"
            )
            error_list = result["error_metrics"].get(error_key, [])
            errors.extend(error_list)

    if not errors:
        print(f"No {error_type} errors found in results")
        return

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(errors, bins=50, edgecolor="black", alpha=0.7)
    ax.set_xlabel(f"{error_type.capitalize()} Error")
    ax.set_ylabel("Frequency")
    ax.set_title(f"Distribution of {error_type.capitalize()} Errors")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_frequency_comparison(
    exact_counts: dict[str, int | float],
    estimated_counts: dict[str, int | float],
    output_path: str,
    max_items: int = 50,
) -> None:
    """Plot scatter plot comparing exact vs estimated frequencies.

    Args:
        exact_counts: Dictionary of exact counts
        estimated_counts: Dictionary of estimated counts
        output_path: Path to save the plot
        max_items: Maximum number of items to plot
    """
    # Get common items
    common_items = set(exact_counts.keys()) & set(estimated_counts.keys())

    if not common_items:
        print("No common items found for comparison")
        return

    # Sort by exact count and take top items
    sorted_items = sorted(
        common_items, key=lambda x: exact_counts.get(x, 0), reverse=True
    )[:max_items]

    exact_values = [exact_counts[item] for item in sorted_items]
    estimated_values = [estimated_counts[item] for item in sorted_items]

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.scatter(exact_values, estimated_values, alpha=0.6, s=50)

    # Add diagonal line (perfect estimation)
    max_val = max(max(exact_values), max(estimated_values))
    ax.plot([0, max_val], [0, max_val], "r--", label="Perfect Estimation", linewidth=2)

    ax.set_xlabel("Exact Count")
    ax.set_ylabel("Estimated Count")
    ax.set_title("Frequency Comparison: Exact vs Estimated")
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_top_k_comparison(
    exact_top_k: list[tuple[str, int | float]],
    estimated_top_k: list[tuple[str, int | float]],
    output_path: str,
    k: int,
) -> None:
    """Plot bar chart comparing top-K items.

    Args:
        exact_top_k: List of (item, count) tuples from exact counter
        estimated_top_k: List of (item, count) tuples from estimated counter
        output_path: Path to save the plot
        k: K value used
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

    # Exact top-K
    if exact_top_k:
        items_exact = [item for item, _ in exact_top_k]
        counts_exact = [count for _, count in exact_top_k]
        ax1.barh(range(len(items_exact)), counts_exact)
        ax1.set_yticks(range(len(items_exact)))
        ax1.set_yticklabels(items_exact)
        ax1.set_xlabel("Count")
        ax1.set_title(f"Exact Top-{k}")
        ax1.invert_yaxis()

    # Estimated top-K
    if estimated_top_k:
        items_est = [item for item, _ in estimated_top_k]
        counts_est = [count for _, count in estimated_top_k]
        ax2.barh(range(len(items_est)), counts_est)
        ax2.set_yticks(range(len(items_est)))
        ax2.set_yticklabels(items_est)
        ax2.set_xlabel("Estimated Count")
        ax2.set_title(f"Estimated Top-{k}")
        ax2.invert_yaxis()

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_performance_metrics(
    results: list[dict[str, Any]],
    output_path: str,
    metric: str = "runtime",
) -> None:
    """Plot performance metrics (runtime or memory) as box plots.

    Args:
        results: List of benchmark result dictionaries
        output_path: Path to save the plot
        metric: Metric to plot ('runtime' or 'memory')
    """
    # Group results by counter type
    counter_types: dict[str, list[float]] = {}

    for result in results:
        counter_type = result.get("counter_type", "unknown")
        if metric == "runtime":
            value = result.get("runtime_seconds")
        elif metric == "memory":
            value = result.get("memory_peak_mb")
        else:
            continue

        if value is not None:
            if counter_type not in counter_types:
                counter_types[counter_type] = []
            counter_types[counter_type].append(value)

    if not counter_types:
        print(f"No {metric} data found in results")
        return

    fig, ax = plt.subplots(figsize=(10, 6))
    data = [values for values in counter_types.values()]
    labels = list(counter_types.keys())

    bp = ax.boxplot(data, labels=labels, patch_artist=True)
    for patch in bp["boxes"]:
        patch.set_facecolor("lightblue")
        patch.set_alpha(0.7)

    ylabel = (
        "Runtime (seconds)" if metric == "runtime" else "Memory Peak (MB)"
    )
    ax.set_ylabel(ylabel)
    ax.set_title(f"{metric.capitalize()} Performance Comparison")
    ax.grid(True, alpha=0.3, axis="y")

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_error_statistics(
    results: list[dict[str, Any]],
    output_path: str,
) -> None:
    """Plot summary statistics of errors.

    Args:
        results: List of benchmark result dictionaries
        output_path: Path to save the plot
    """
    # Extract error statistics
    stats_data: list[dict[str, Any]] = []

    for result in results:
        if result.get("error_metrics"):
            error_metrics = result["error_metrics"]
            stats_data.append(
                {
                    "counter_type": result.get("counter_type", "unknown"),
                    "mean_abs_error": error_metrics.get("mean_absolute_error", 0),
                    "max_abs_error": error_metrics.get("max_absolute_error", 0),
                    "mean_rel_error": error_metrics.get("mean_relative_error", 0),
                    "max_rel_error": error_metrics.get("max_relative_error", 0),
                }
            )

    if not stats_data:
        print("No error statistics found in results")
        return

    df = pd.DataFrame(stats_data)

    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

    # Mean absolute error
    df.groupby("counter_type")["mean_abs_error"].mean().plot(
        kind="bar", ax=ax1, color="skyblue"
    )
    ax1.set_ylabel("Mean Absolute Error")
    ax1.set_title("Mean Absolute Error by Counter Type")
    ax1.tick_params(axis="x", rotation=45)

    # Max absolute error
    df.groupby("counter_type")["max_abs_error"].mean().plot(
        kind="bar", ax=ax2, color="lightcoral"
    )
    ax2.set_ylabel("Max Absolute Error")
    ax2.set_title("Max Absolute Error by Counter Type")
    ax2.tick_params(axis="x", rotation=45)

    # Mean relative error
    df.groupby("counter_type")["mean_rel_error"].mean().plot(
        kind="bar", ax=ax3, color="lightgreen"
    )
    ax3.set_ylabel("Mean Relative Error")
    ax3.set_title("Mean Relative Error by Counter Type")
    ax3.tick_params(axis="x", rotation=45)

    # Max relative error
    df.groupby("counter_type")["max_rel_error"].mean().plot(
        kind="bar", ax=ax4, color="plum"
    )
    ax4.set_ylabel("Max Relative Error")
    ax4.set_title("Max Relative Error by Counter Type")
    ax4.tick_params(axis="x", rotation=45)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def generate_all_plots(
    results_file: str,
    output_dir: str,
    plot_format: str = "png",
) -> None:
    """Generate all plots from benchmark results.

    Args:
        results_file: Path to JSON file with benchmark results
        output_dir: Directory to save plots
        plot_format: Format for plots ('png', 'pdf', 'svg')
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    results = load_results_json(results_file)

    if not results:
        print("No results found in file")
        return

    # Error distributions
    plot_error_distribution(
        results,
        str(output_path / f"error_distribution_absolute.{plot_format}"),
        error_type="absolute",
    )
    plot_error_distribution(
        results,
        str(output_path / f"error_distribution_relative.{plot_format}"),
        error_type="relative",
    )

    # Performance metrics
    plot_performance_metrics(
        results,
        str(output_path / f"performance_runtime.{plot_format}"),
        metric="runtime",
    )
    plot_performance_metrics(
        results,
        str(output_path / f"performance_memory.{plot_format}"),
        metric="memory",
    )

    # Error statistics
    plot_error_statistics(results, str(output_path / f"error_statistics.{plot_format}"))

    print(f"All plots saved to {output_dir}")

