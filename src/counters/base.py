from abc import ABC, abstractmethod


class BaseCounter(ABC):
    """Abstract base class for all counter implementations."""

    @abstractmethod
    def update(self, item: int) -> None:
        """Process a single item and update the counter.

        Args:
            item: The item to process
        """
        pass

    @abstractmethod
    def get_count(self, item: int) -> int | float:
        """Get the count or estimate for a specific item.

        Args:
            item: The item to get the count for

        Returns:
            The count or estimated count for the item
        """
        pass

    @abstractmethod
    def get_all_counts(self) -> dict[int, int | float]:
        """Get all tracked counts.

        Returns:
            Dictionary mapping items to their counts/estimates
        """
        pass

    @abstractmethod
    def reset(self) -> None:
        """Reset the counter state."""
        pass

    @abstractmethod
    def get_top_k(self, k: int) -> list[tuple[int, int | float]]:
        """Get the top K items by count/estimate.

        Args:
            k: Number of top items to return

        Returns:
            List of tuples (item, count) sorted by count descending
        """
        pass
