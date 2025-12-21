"""Plotting module for visualizing benchmark results."""

from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import polars as pl

from src.benchmark import BenchmarkResult, load_results_json


def plot_error_distribution(
    results: list[BenchmarkResult],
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
        if result.error_metrics:
            error_key = "absolute_errors" if error_type == "absolute" else "relative_errors"
            error_list = result.error_metrics.get(error_key, [])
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
    sorted_items = sorted(common_items, key=lambda x: exact_counts.get(x, 0), reverse=True)[
        :max_items
    ]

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
    results: list[BenchmarkResult],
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
        counter_type = result.counter_type
        if metric == "runtime":
            value = result.runtime_seconds
        elif metric == "memory":
            value = result.memory_peak_mb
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

    ylabel = "Runtime (seconds)" if metric == "runtime" else "Memory Peak (MB)"
    ax.set_ylabel(ylabel)
    ax.set_title(f"{metric.capitalize()} Performance Comparison")
    ax.grid(True, alpha=0.3, axis="y")

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_error_statistics(
    results: list[BenchmarkResult],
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
        if result.error_metrics:
            error_metrics = result.error_metrics
            stats_data.append(
                {
                    "counter_type": result.counter_type,
                    "mean_abs_error": error_metrics.get("mean_absolute_error", 0),
                    "max_abs_error": error_metrics.get("max_absolute_error", 0),
                    "mean_rel_error": error_metrics.get("mean_relative_error", 0),
                    "max_rel_error": error_metrics.get("max_relative_error", 0),
                }
            )

    if not stats_data:
        print("No error statistics found in results")
        return

    df = pl.DataFrame(stats_data)

    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))

    # Mean absolute error
    ax1.bar(df["counter_type"], df["mean_abs_error"], color="skyblue")
    ax1.set_ylabel("Mean Absolute Error")
    ax1.set_title("Mean Absolute Error by Counter Type")
    ax1.tick_params(axis="x", rotation=45)

    # Max absolute error
    ax2.bar(df["counter_type"], df["max_abs_error"], color="lightcoral")
    ax2.set_ylabel("Max Absolute Error")
    ax2.set_title("Max Absolute Error by Counter Type")
    ax2.tick_params(axis="x", rotation=45)

    # Mean relative error
    ax3.bar(df["counter_type"], df["mean_rel_error"], color="lightgreen")
    ax3.set_ylabel("Mean Relative Error")
    ax3.set_title("Mean Relative Error by Counter Type")
    ax3.tick_params(axis="x", rotation=45)

    # Max relative error
    ax4.bar(df["counter_type"], df["max_rel_error"], color="plum")
    ax4.set_ylabel("Max Relative Error")
    ax4.set_title("Max Relative Error by Counter Type")
    ax4.tick_params(axis="x", rotation=45)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_error_vs_frequency(
    results: list[BenchmarkResult],
    output_path: str,
    error_type: str = "absolute",
) -> None:
    """Plot error vs exact frequency scatter plot.

    Note: Since exact counts aren't stored, this uses error distributions
    grouped by counter type to show error patterns.

    Args:
        results: List of benchmark results
        output_path: Path to save the plot
        error_type: Type of error ('absolute' or 'relative')
    """
    fig, ax = plt.subplots(figsize=(12, 8))

    # Group errors by counter type
    for counter_type in set(r.counter_type for r in results if r.error_metrics):
        errors: list[float] = []
        for result in results:
            if result.counter_type == counter_type and result.error_metrics:
                error_key = "absolute_errors" if error_type == "absolute" else "relative_errors"
                error_list = result.error_metrics.get(error_key, [])
                errors.extend(error_list)

        if errors:
            # Create frequency-like bins for visualization
            # Sort errors and use index as proxy for frequency rank
            sorted_errors = sorted(errors)
            indices = list(range(len(sorted_errors)))
            ax.scatter(
                indices,
                sorted_errors,
                alpha=0.5,
                s=20,
                label=counter_type.replace("_", " ").title(),
            )

    ax.set_xlabel("Item Index (sorted by error)")
    ax.set_ylabel(f"{error_type.capitalize()} Error")
    ax.set_title(f"Error Distribution by Counter Type ({error_type.capitalize()})")
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_topk_precision_recall_vs_k(
    results: list[BenchmarkResult],
    output_path: str,
) -> None:
    """Plot precision and recall vs K value for top-K analysis.

    Args:
        results: List of benchmark results
        output_path: Path to save the plot
    """
    # Extract Space-Saving results with k_value and top_k_metrics
    k_data: dict[int, list[dict[str, float]]] = {}

    for result in results:
        if result.k_value is not None and result.top_k_metrics:
            k = result.k_value
            if k not in k_data:
                k_data[k] = []
            k_data[k].append(result.top_k_metrics)

    if not k_data:
        print("No top-K metrics found for Space-Saving counters")
        return

    # Calculate mean precision and recall per k
    k_values = sorted(k_data.keys())
    mean_precision = []
    mean_recall = []
    std_precision = []
    std_recall = []

    for k in k_values:
        precisions = [m["precision"] for m in k_data[k]]
        recalls = [m["recall"] for m in k_data[k]]
        mean_precision.append(np.mean(precisions))
        mean_recall.append(np.mean(recalls))
        std_precision.append(np.std(precisions) if len(precisions) > 1 else 0)
        std_recall.append(np.std(recalls) if len(recalls) > 1 else 0)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.errorbar(
        k_values,
        mean_precision,
        yerr=std_precision,
        marker="o",
        label="Precision",
        capsize=5,
        linewidth=2,
    )
    ax.errorbar(
        k_values,
        mean_recall,
        yerr=std_recall,
        marker="s",
        label="Recall",
        capsize=5,
        linewidth=2,
    )

    ax.set_xlabel("K Value (Space-Saving Capacity)")
    ax.set_ylabel("Score")
    ax.set_title("Top-K Precision and Recall vs K Value")
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.set_ylim([0, 1.1])

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_space_saving_k_sensitivity(
    results: list[BenchmarkResult],
    output_path: str,
) -> None:
    """Plot mean absolute error vs K value for Space-Saving counter.

    Args:
        results: List of benchmark results
        output_path: Path to save the plot
    """
    # Group Space-Saving results by k_value
    k_data: dict[int, list[float]] = {}

    for result in results:
        if result.k_value is not None and result.error_metrics:
            k = result.k_value
            mae = result.error_metrics.get("mean_absolute_error", 0)
            if k not in k_data:
                k_data[k] = []
            k_data[k].append(mae)

    if not k_data:
        print("No Space-Saving results with k_value found")
        return

    k_values = sorted(k_data.keys())
    mean_mae = [np.mean(k_data[k]) for k in k_values]
    std_mae = [np.std(k_data[k]) if len(k_data[k]) > 1 else 0 for k in k_values]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.errorbar(
        k_values,
        mean_mae,
        yerr=std_mae,
        marker="o",
        capsize=5,
        linewidth=2,
        markersize=8,
        color="steelblue",
    )

    ax.set_xlabel("K Value (Space-Saving Capacity)")
    ax.set_ylabel("Mean Absolute Error")
    ax.set_title("Space-Saving: Mean Absolute Error vs K Value")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_probability_variance(
    results: list[BenchmarkResult],
    output_path: str,
) -> None:
    """Plot error variance across iterations for probability counter.

    Args:
        results: List of benchmark results
        output_path: Path to save the plot
    """
    # Filter probability counter results
    prob_results = [
        r for r in results if r.counter_type == "probability" and r.error_metrics is not None
    ]

    if not prob_results:
        print("No probability counter results found")
        return

    # Extract error metrics
    mae_values = [r.error_metrics.get("mean_absolute_error", 0) for r in prob_results]
    mre_values = [r.error_metrics.get("mean_relative_error", 0) for r in prob_results]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Mean Absolute Error distribution
    ax1.boxplot([mae_values], labels=["Probability Counter"])
    ax1.set_ylabel("Mean Absolute Error")
    ax1.set_title("MAE Variance Across Iterations")
    ax1.grid(True, alpha=0.3, axis="y")

    # Mean Relative Error distribution
    ax2.boxplot([mre_values], labels=["Probability Counter"])
    ax2.set_ylabel("Mean Relative Error")
    ax2.set_title("MRE Variance Across Iterations")
    ax2.grid(True, alpha=0.3, axis="y")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_ranking_correlation(
    results: list[BenchmarkResult],
    output_path: str,
) -> None:
    """Plot ranking correlation analysis.

    Uses top-K precision as a proxy for ranking quality since exact rankings
    aren't stored in results.

    Args:
        results: List of benchmark results
        output_path: Path to save the plot
    """
    # Group by counter type and calculate average precision (proxy for ranking quality)
    counter_data: dict[str, list[float]] = {}

    for result in results:
        if result.top_k_metrics:
            counter_type = result.counter_type
            precision = result.top_k_metrics.get("precision", 0)
            if counter_type not in counter_data:
                counter_data[counter_type] = []
            counter_data[counter_type].append(precision)

    if not counter_data:
        print("No top-K metrics found for ranking analysis")
        return

    counter_types = list(counter_data.keys())
    mean_precision = [np.mean(counter_data[ct]) for ct in counter_types]
    std_precision = [
        np.std(counter_data[ct]) if len(counter_data[ct]) > 1 else 0 for ct in counter_types
    ]

    fig, ax = plt.subplots(figsize=(10, 6))
    x_pos = np.arange(len(counter_types))
    ax.bar(
        x_pos,
        mean_precision,
        yerr=std_precision,
        capsize=5,
        alpha=0.7,
        color="teal",
    )

    ax.set_xlabel("Counter Type")
    ax.set_ylabel("Mean Precision (Ranking Quality)")
    ax.set_title("Ranking Preservation: Top-K Precision by Counter Type")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(
        [ct.replace("_", " ").title() for ct in counter_types], rotation=45, ha="right"
    )
    ax.grid(True, alpha=0.3, axis="y")
    ax.set_ylim([0, 1.1])

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_error_cdf(
    results: list[BenchmarkResult],
    output_path: str,
    error_type: str = "absolute",
) -> None:
    """Plot cumulative distribution function of errors.

    Args:
        results: List of benchmark results
        output_path: Path to save the plot
        error_type: Type of error ('absolute' or 'relative')
    """
    fig, ax = plt.subplots(figsize=(10, 6))

    # Group errors by counter type
    for counter_type in set(r.counter_type for r in results if r.error_metrics):
        errors: list[float] = []
        for result in results:
            if result.counter_type == counter_type and result.error_metrics:
                error_key = "absolute_errors" if error_type == "absolute" else "relative_errors"
                error_list = result.error_metrics.get(error_key, [])
                errors.extend(error_list)

        if errors:
            sorted_errors = np.sort(errors)
            cumulative = np.arange(1, len(sorted_errors) + 1) / len(sorted_errors)
            ax.plot(
                sorted_errors,
                cumulative,
                label=counter_type.replace("_", " ").title(),
                linewidth=2,
            )

    ax.set_xlabel(f"{error_type.capitalize()} Error")
    ax.set_ylabel("Cumulative Probability")
    ax.set_title(f"Cumulative Distribution of {error_type.capitalize()} Errors")
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_comparison_heatmap(
    results: list[BenchmarkResult],
    output_path: str,
) -> None:
    """Plot comparison heatmap of all metrics across counter types.

    Args:
        results: List of benchmark results
        output_path: Path to save the plot
    """
    # Aggregate metrics by counter type
    counter_metrics: dict[str, dict[str, float]] = {}

    for result in results:
        ct = result.counter_type
        if ct not in counter_metrics:
            counter_metrics[ct] = {
                "mae": [],
                "mre": [],
                "precision": [],
                "recall": [],
                "runtime": [],
                "memory": [],
            }

        if result.error_metrics:
            counter_metrics[ct]["mae"].append(result.error_metrics.get("mean_absolute_error", 0))
            counter_metrics[ct]["mre"].append(result.error_metrics.get("mean_relative_error", 0))

        if result.top_k_metrics:
            counter_metrics[ct]["precision"].append(result.top_k_metrics.get("precision", 0))
            counter_metrics[ct]["recall"].append(result.top_k_metrics.get("recall", 0))

        if result.runtime_seconds is not None:
            counter_metrics[ct]["runtime"].append(result.runtime_seconds)

        if result.memory_peak_mb is not None:
            counter_metrics[ct]["memory"].append(result.memory_peak_mb)

    # Calculate means
    heatmap_data: list[list[float]] = []
    counter_types = sorted(counter_metrics.keys())
    metric_names = ["MAE", "MRE", "Precision", "Recall", "Runtime (s)", "Memory (MB)"]

    for ct in counter_types:
        row = []
        metrics = counter_metrics[ct]
        row.append(np.mean(metrics["mae"]) if metrics["mae"] else 0)
        row.append(np.mean(metrics["mre"]) if metrics["mre"] else 0)
        row.append(np.mean(metrics["precision"]) if metrics["precision"] else 0)
        row.append(np.mean(metrics["recall"]) if metrics["recall"] else 0)
        row.append(np.mean(metrics["runtime"]) if metrics["runtime"] else 0)
        row.append(np.mean(metrics["memory"]) if metrics["memory"] else 0)
        heatmap_data.append(row)

    # Normalize each metric column for better visualization
    heatmap_array = np.array(heatmap_data)
    normalized = np.zeros_like(heatmap_array)
    for i in range(heatmap_array.shape[1]):
        col = heatmap_array[:, i]
        if col.max() > col.min():
            # For error metrics (MAE, MRE), lower is better - invert
            if i < 2:
                normalized[:, i] = 1 - (col - col.min()) / (col.max() - col.min())
            # For quality metrics (Precision, Recall), higher is better
            elif i < 4:
                normalized[:, i] = (col - col.min()) / (col.max() - col.min())
            # For performance metrics (Runtime, Memory), lower is better - invert
            else:
                normalized[:, i] = 1 - (col - col.min()) / (col.max() - col.min())

    fig, ax = plt.subplots(figsize=(12, 8))
    im = ax.imshow(normalized, cmap="RdYlGn", aspect="auto", vmin=0, vmax=1)

    # Set ticks and labels
    ax.set_xticks(np.arange(len(metric_names)))
    ax.set_yticks(np.arange(len(counter_types)))
    ax.set_xticklabels(metric_names)
    ax.set_yticklabels([ct.replace("_", " ").title() for ct in counter_types])

    # Add text annotations with actual values
    for i in range(len(counter_types)):
        for j in range(len(metric_names)):
            text = ax.text(
                j,
                i,
                f"{heatmap_array[i, j]:.2f}",
                ha="center",
                va="center",
                color="black" if normalized[i, j] > 0.5 else "white",
                fontsize=9,
            )

    ax.set_title("Counter Comparison Heatmap (Normalized: Green=Better, Red=Worse)")
    plt.colorbar(im, ax=ax, label="Normalized Performance")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()


def plot_error_by_frequency_bin(
    results: list[BenchmarkResult],
    output_path: str,
    error_type: str = "absolute",
    num_bins: int = 5,
) -> None:
    """Plot average error grouped by frequency bins.

    Since exact frequencies aren't stored, this bins errors themselves
    to show error distribution patterns.

    Args:
        results: List of benchmark results
        output_path: Path to save the plot
        error_type: Type of error ('absolute' or 'relative')
        num_bins: Number of bins to use
    """
    # Collect all errors by counter type
    counter_errors: dict[str, list[float]] = {}

    for result in results:
        if result.error_metrics:
            ct = result.counter_type
            error_key = "absolute_errors" if error_type == "absolute" else "relative_errors"
            error_list = result.error_metrics.get(error_key, [])
            if ct not in counter_errors:
                counter_errors[ct] = []
            counter_errors[ct].extend(error_list)

    if not counter_errors:
        print(f"No {error_type} errors found")
        return

    # Find global error range for consistent binning
    all_errors = []
    for errors in counter_errors.values():
        all_errors.extend(errors)

    if not all_errors:
        return

    min_err = min(all_errors)
    max_err = max(all_errors)
    bin_edges = np.linspace(min_err, max_err, num_bins + 1)

    # Calculate mean error per bin for each counter type
    counter_types = sorted(counter_errors.keys())
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    width = bin_edges[1] - bin_edges[0]

    x = np.arange(len(bin_centers))
    total_width = 0.8
    bar_width = total_width / len(counter_types)

    fig, ax = plt.subplots(figsize=(12, 6))

    for i, ct in enumerate(counter_types):
        errors = counter_errors[ct]
        bin_means = []
        for j in range(len(bin_edges) - 1):
            bin_errors = [e for e in errors if bin_edges[j] <= e < bin_edges[j + 1]]
            if j == len(bin_edges) - 2:  # Include right edge for last bin
                bin_errors = [e for e in errors if bin_edges[j] <= e <= bin_edges[j + 1]]
            bin_means.append(np.mean(bin_errors) if bin_errors else 0)

        offset = (i - len(counter_types) / 2 + 0.5) * bar_width
        ax.bar(
            x + offset,
            bin_means,
            bar_width,
            label=ct.replace("_", " ").title(),
            alpha=0.7,
        )

    ax.set_xlabel(f"Error Bin ({error_type.capitalize()})")
    ax.set_ylabel(f"Mean Error in Bin ({error_type.capitalize()})")
    ax.set_title(f"Error Distribution by Frequency Bins ({error_type.capitalize()})")
    ax.set_xticks(x)
    ax.set_xticklabels(
        [f"{bin_edges[i]:.2f}-{bin_edges[i + 1]:.2f}" for i in range(len(bin_edges) - 1)],
        rotation=45,
        ha="right",
    )
    ax.legend()
    ax.grid(True, alpha=0.3, axis="y")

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
        output_path / f"error_distribution_absolute.{plot_format}",
        error_type="absolute",
    )
    plot_error_distribution(
        results,
        output_path / f"error_distribution_relative.{plot_format}",
        error_type="relative",
    )

    # Performance metrics
    plot_performance_metrics(
        results,
        output_path / f"performance_runtime.{plot_format}",
        metric="runtime",
    )
    plot_performance_metrics(
        results,
        output_path / f"performance_memory.{plot_format}",
        metric="memory",
    )

    # Error statistics
    plot_error_statistics(results, output_path / f"error_statistics.{plot_format}")

    # New plots from plan
    # Error vs frequency (using available data)
    plot_error_vs_frequency(
        results,
        output_path / f"error_vs_frequency_absolute.{plot_format}",
        error_type="absolute",
    )
    plot_error_vs_frequency(
        results,
        output_path / f"error_vs_frequency_relative.{plot_format}",
        error_type="relative",
    )

    # Top-K precision/recall vs K
    plot_topk_precision_recall_vs_k(
        results,
        output_path / f"topk_precision_recall_vs_k.{plot_format}",
    )

    # Space-Saving K sensitivity
    plot_space_saving_k_sensitivity(
        results,
        output_path / f"space_saving_k_sensitivity.{plot_format}",
    )

    # Probability counter variance
    plot_probability_variance(
        results,
        output_path / f"probability_variance.{plot_format}",
    )

    # Ranking correlation
    plot_ranking_correlation(
        results,
        output_path / f"ranking_correlation.{plot_format}",
    )

    # Error CDF
    plot_error_cdf(
        results,
        output_path / f"error_cdf_absolute.{plot_format}",
        error_type="absolute",
    )
    plot_error_cdf(
        results,
        output_path / f"error_cdf_relative.{plot_format}",
        error_type="relative",
    )

    # Comparison heatmap
    plot_comparison_heatmap(
        results,
        output_path / f"comparison_heatmap.{plot_format}",
    )

    # Error by frequency bin
    plot_error_by_frequency_bin(
        results,
        output_path / f"error_by_frequency_bin_absolute.{plot_format}",
        error_type="absolute",
    )
    plot_error_by_frequency_bin(
        results,
        output_path / f"error_by_frequency_bin_relative.{plot_format}",
        error_type="relative",
    )

    print(f"All plots saved to {output_dir}")
