import heapq
from collections import defaultdict
from typing import Tuple, List

from src.counters.base import BaseCounter


class FrequentCounter(BaseCounter):
    """Frequent counter that estimates the frequency of items using lossy counting.
    
    Implements the lossy counting algorithm for finding frequent items in data streams.
    The algorithm guarantees that all items with frequency > εN are found, and the
    estimated frequency has error at most εN, where ε = 1/k.
    """

    def __init__(self, k: int):
        """Initialize a frequent counter.
        
        Args:
            k: Parameter controlling the error bound (ε = 1/k)
        """
        if k <= 0:
            raise ValueError("k must be positive")
        
        self._k = k
        self._epsilon = 1.0 / k
        self._bucket_width = 1.0 / self._epsilon
        self._current_bucket = 1
        
        # Dictionary to store (item, frequency, max_error) tuples
        self._counters: dict[int, Tuple[int, int]] = {}
        self._total_items = 0

    def update(self, item: int) -> None:
        """Process a single item using lossy counting algorithm.
        
        Args:
            item: The item to process
        """
        self._total_items += 1
        
        # Check if we need to prune
        if self._total_items % int(self._bucket_width) == 0:
            self._prune()
            self._current_bucket += 1
        
        # Update the counter for the item
        if item in self._counters:
            freq, delta = self._counters[item]
            self._counters[item] = (freq + 1, delta)
        else:
            self._counters[item] = (1, self._current_bucket - 1)

    def _prune(self) -> None:
        """Prune infrequent items from the counter."""
        prune_items = []
        for item, (freq, delta) in self._counters.items():
            if freq + delta <= self._current_bucket:
                prune_items.append(item)
        
        for item in prune_items:
            del self._counters[item]

    def get_count(self, item: int) -> float:
        """Get the estimated frequency for an item.
        
        Args:
            item: The item to get the estimate for
            
        Returns:
            The estimated frequency, or 0 if item is not tracked
        """
        if item in self._counters:
            freq, _ = self._counters[item]
            return freq
        return 0.0

    def get_all_counts(self) -> dict[int, float]:
        """Get all tracked frequency estimates.
        
        Returns:
            Dictionary mapping items to their frequency estimates
        """
        return {item: freq for item, (freq, _) in self._counters.items()}

    def reset(self) -> None:
        """Reset the counter, clearing all counts."""
        self._counters.clear()
        self._total_items = 0
        self._current_bucket = 1

    def get_top_k(self, k: int) -> List[Tuple[int, float]]:
        """Get the top K items by estimated frequency.
        
        Args:
            k: Number of top items to return
            
        Returns:
            List of tuples (item, frequency) sorted by frequency descending
        """
        items_with_freq = [(item, freq) for item, (freq, _) in self._counters.items()]
        sorted_items = sorted(items_with_freq, key=lambda x: x[1], reverse=True)
        return sorted_items[:k]

    def get_frequent_items(self, min_frequency_ratio: float = None) -> List[Tuple[int, float]]:
        """Get items that exceed a frequency threshold.
        
        Args:
            min_frequency_ratio: Minimum frequency ratio (f/N) threshold.
                                If None, uses the theoretical guarantee threshold.
        
        Returns:
            List of tuples (item, frequency) for frequent items
        """
        if min_frequency_ratio is None:
            min_frequency_ratio = self._epsilon
        
        min_freq = min_frequency_ratio * self._total_items
        frequent_items = []
        
        for item, (freq, delta) in self._counters.items():
            if freq >= min_freq:
                frequent_items.append((item, freq))
        
        return sorted(frequent_items, key=lambda x: x[1], reverse=True)

    @property
    def epsilon(self) -> float:
        """Get the error parameter ε."""
        return self._epsilon

    @property
    def total_items(self) -> int:
        """Get the total number of items processed."""
        return self._total_items

    @property
    def memory_usage(self) -> int:
        """Get the current number of counters being used."""
        return len(self._counters)
