"""Sorted search API."""

from src.bounds import lower_bound


def find_first(nums: list[int], target: int) -> int:
    """Return first index of target in sorted nums, or -1 if absent."""
    idx = lower_bound(nums, target)
    if idx < len(nums) and nums[idx] == target:
        return idx
    return -1
