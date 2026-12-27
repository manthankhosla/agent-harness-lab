"""Binary search boundary helpers."""


def lower_bound(nums: list[int], target: int) -> int:
    """Return smallest index i where nums[i] >= target, or len(nums)."""
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo
