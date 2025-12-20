import random
from src.counters.base import BaseCounter


class ProbabilityCounter(BaseCounter):
    """Probability counter with fixed probability p = 1/8.

    Only increments the counter with probability p, then scales estimates by 1/p.
    """

    def __init__(self, probability: float = 1.0 / 8.0, seed: int | None = None) -> None:
        """Initialize a probability counter.

        Args:
            probability: The probability of incrementing (default: 1/8)
            seed: Random seed for reproducibility
        """
        self._probability = probability
        self._scale_factor = 1.0 / probability
        self._counts: dict[int, int] = {}
        if seed is not None:
            random.seed(seed)

    def update(self, item: int) -> None:
        """Increment the count with probability p.

        Args:
            item: The item to potentially count
        """
        if random.random() < self._probability:
            self._counts[item] = self._counts.get(item, 0) + 1

    def get_count(self, item: int) -> float:
        """Get the estimated count for an item (scaled by 1/p).

        Args:
            item: The item to get the estimate for

        Returns:
            The estimated count scaled by 1/p, or 0 if never incremented
        """
        raw_count = self._counts.get(item, 0)
        return raw_count * self._scale_factor

    def get_all_counts(self) -> dict[int, float]:
        """Get all tracked counts (scaled estimates).

        Returns:
            Dictionary mapping items to their scaled estimated counts
        """
        return {item: count * self._scale_factor for item, count in self._counts.items()}

    def reset(self) -> None:
        """Reset the counter, clearing all counts."""
        self._counts.clear()

    def get_top_k(self, k: int) -> list[tuple[int, float]]:
        """Get the top K items by estimated count.

        Args:
            k: Number of top items to return

        Returns:
            List of tuples (item, estimated_count) sorted by count descending
        """
        scaled_counts = {item: count * self._scale_factor for item, count in self._counts.items()}
        sorted_items = sorted(scaled_counts.items(), key=lambda x: x[1], reverse=True)
        return sorted_items[:k]
