"""Utility functions for error calculation and metrics."""

from typing import Any


def absolute_error(exact: float, estimated: float) -> float:
    """Calculate absolute error between exact and estimated values.

    Args:
        exact: Exact value
        estimated: Estimated value

    Returns:
        Absolute error |exact - estimated|
    """
    return abs(exact - estimated)


def relative_error(exact: float, estimated: float) -> float | None:
    """Calculate relative error between exact and estimated values.

    Args:
        exact: Exact value
        estimated: Estimated value

    Returns:
        Relative error |exact - estimated| / exact, or None if exact is 0
    """
    if exact == 0:
        return None
    return abs(exact - estimated) / exact


def calculate_error_metrics(
    exact_counts: dict[str, int | float],
    estimated_counts: dict[str, int | float],
) -> dict[str, Any]:
    """Calculate error metrics comparing exact and estimated counts.

    Args:
        exact_counts: Dictionary of exact counts
        estimated_counts: Dictionary of estimated counts

    Returns:
        Dictionary containing error statistics:
        - absolute_errors: List of absolute errors
        - relative_errors: List of relative errors (excluding None values)
        - mean_absolute_error: Mean absolute error
        - mean_relative_error: Mean relative error
        - max_absolute_error: Maximum absolute error
        - max_relative_error: Maximum relative error
        - min_absolute_error: Minimum absolute error
        - min_relative_error: Minimum relative error
    """
    # Get all unique items from both dictionaries
    all_items = set(exact_counts.keys()) | set(estimated_counts.keys())

    absolute_errors: list[float] = []
    relative_errors: list[float] = []

    for item in all_items:
        exact = float(exact_counts.get(item, 0))
        estimated = float(estimated_counts.get(item, 0))

        abs_err = absolute_error(exact, estimated)
        absolute_errors.append(abs_err)

        rel_err = relative_error(exact, estimated)
        if rel_err is not None:
            relative_errors.append(rel_err)

    result: dict[str, Any] = {
        "absolute_errors": absolute_errors,
        "relative_errors": relative_errors,
    }

    if absolute_errors:
        result["mean_absolute_error"] = sum(absolute_errors) / len(absolute_errors)
        result["max_absolute_error"] = max(absolute_errors)
        result["min_absolute_error"] = min(absolute_errors)
    else:
        result["mean_absolute_error"] = 0.0
        result["max_absolute_error"] = 0.0
        result["min_absolute_error"] = 0.0

    if relative_errors:
        result["mean_relative_error"] = sum(relative_errors) / len(relative_errors)
        result["max_relative_error"] = max(relative_errors)
        result["min_relative_error"] = min(relative_errors)
    else:
        result["mean_relative_error"] = 0.0
        result["max_relative_error"] = 0.0
        result["min_relative_error"] = 0.0

    return result


def top_k_precision_recall(
    exact_top_k: list[tuple[str, int | float]],
    estimated_top_k: list[tuple[str, int | float]],
) -> dict[str, float]:
    """Calculate precision and recall for top-K items.

    Args:
        exact_top_k: List of (item, count) tuples from exact counter
        estimated_top_k: List of (item, count) tuples from estimated counter

    Returns:
        Dictionary with 'precision' and 'recall' values
    """
    exact_items = {item for item, _ in exact_top_k}
    estimated_items = {item for item, _ in estimated_top_k}

    if not exact_items:
        return {"precision": 0.0, "recall": 0.0}

    # True positives: items in both sets
    true_positives = len(exact_items & estimated_items)

    # Precision: TP / (TP + FP) = TP / |estimated|
    precision = (
        true_positives / len(estimated_items) if estimated_items else 0.0
    )

    # Recall: TP / (TP + FN) = TP / |exact|
    recall = true_positives / len(exact_items)

    return {"precision": precision, "recall": recall}

