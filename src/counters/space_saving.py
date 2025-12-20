from src.counters.base import BaseCounter


class SpaceSavingCounter(BaseCounter):
    """Space-Saving counter for frequent items estimation.

    Maintains k counters and uses the Space-Saving algorithm to track
    the most frequent items with bounded error.
    """

    def __init__(self, k: int) -> None:
        """Initialize a Space-Saving counter.

        Args:
            k: Number of counters to maintain (k = 1/ε)
        """
        if k <= 0:
            raise ValueError("k must be positive")
        self._k = k
        # Dictionary mapping items to their counts
        self._counts: dict[str, int] = {}
        # Total number of items processed
        self._total_items = 0

    def _find_min_item(self) -> tuple[str, int] | None:
        """Find the item with minimum count.

        Returns:
            Tuple of (item, count) with minimum count, or None if empty
        """
        if not self._counts:
            return None
        return min(self._counts.items(), key=lambda x: x[1])

    def update(self, item: str) -> None:
        """Process a single item using the Space-Saving algorithm.

        Args:
            item: The item to process
        """
        self._total_items += 1

        if item in self._counts:
            # Item is already tracked, increment its count
            self._counts[item] += 1
        elif len(self._counts) < self._k:
            # Space available, add new item
            self._counts[item] = 1
        else:
            # Full, replace item with minimum count
            min_result = self._find_min_item()
            if min_result is not None:
                min_item, min_count = min_result
                # Remove the old item
                del self._counts[min_item]
                # Add new item with count = min_count + 1
                self._counts[item] = min_count + 1

    def get_count(self, item: str) -> int:
        """Get the estimated count for an item.

        Args:
            item: The item to get the estimate for

        Returns:
            The estimated count, or 0 if item is not tracked
        """
        return self._counts.get(item, 0)

    def get_all_counts(self) -> dict[str, int]:
        """Get all tracked counts.

        Returns:
            Dictionary mapping items to their estimated counts
        """
        return self._counts.copy()

    def reset(self) -> None:
        """Reset the counter, clearing all counts."""
        self._counts.clear()
        self._total_items = 0

    def get_top_k(self, k: int) -> list[tuple[str, int]]:
        """Get the top K items by estimated count.

        Args:
            k: Number of top items to return

        Returns:
            List of tuples (item, count) sorted by count descending
        """
        sorted_items = sorted(self._counts.items(), key=lambda x: x[1], reverse=True)
        return sorted_items[:k]

    @property
    def capacity(self) -> int:
        """Get the capacity (k) of this counter."""
        return self._k

    @property
    def total_items(self) -> int:
        """Get the total number of items processed."""
        return self._total_items
