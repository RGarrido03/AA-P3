from src.counters.base import BaseCounter


class ExactCounter(BaseCounter):
    """Exact counter that tracks the precise count of each item."""

    def __init__(self) -> None:
        """Initialize an empty exact counter."""
        self._counts: dict[str, int] = {}

    def update(self, item: str) -> None:
        """Increment the count for the given item.

        Args:
            item: The item to count
        """
        self._counts[item] = self._counts.get(item, 0) + 1

    def get_count(self, item: str) -> int:
        """Get the exact count for an item.

        Args:
            item: The item to get the count for

        Returns:
            The exact count, or 0 if the item was never seen
        """
        return self._counts.get(item, 0)

    def get_all_counts(self) -> dict[str, int]:
        """Get all tracked counts.

        Returns:
            Dictionary mapping items to their exact counts
        """
        return self._counts.copy()

    def reset(self) -> None:
        """Reset the counter, clearing all counts."""
        self._counts.clear()

    def get_top_k(self, k: int) -> list[tuple[str, int]]:
        """Get the top K items by count.

        Args:
            k: Number of top items to return

        Returns:
            List of tuples (item, count) sorted by count descending
        """
        sorted_items = sorted(self._counts.items(), key=lambda x: x[1], reverse=True)
        return sorted_items[:k]
