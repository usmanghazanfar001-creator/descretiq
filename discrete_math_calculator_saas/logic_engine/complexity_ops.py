"""Algorithms & Complexity engine: growth-rate comparison of common complexity
classes, plus step-traced sorting/searching algorithms."""
import math


class ComplexityError(Exception):
    pass


COMPLEXITY_FUNCTIONS = {
    "O(1)": lambda n: 1,
    "O(log n)": lambda n: math.log2(n) if n > 0 else 0,
    "O(n)": lambda n: n,
    "O(n log n)": lambda n: n * math.log2(n) if n > 0 else 0,
    "O(n^2)": lambda n: n ** 2,
    "O(n^3)": lambda n: n ** 3,
    "O(2^n)": lambda n: 2 ** n if n <= 60 else float("inf"),
    "O(n!)": lambda n: math.factorial(n) if n <= 20 else float("inf"),
}


def compare_growth(n):
    if n < 1:
        raise ComplexityError("n must be at least 1.")
    if n > 10 ** 6:
        raise ComplexityError("n is too large to compute directly here (try a smaller n).")
    values = {}
    for name, f in COMPLEXITY_FUNCTIONS.items():
        try:
            values[name] = f(n)
        except (OverflowError, ValueError):
            values[name] = float("inf")
    ranked = sorted(values.items(), key=lambda kv: kv[1])
    return {"n": n, "values": values, "ranked_smallest_to_largest": [name for name, _ in ranked]}


def bubble_sort_steps(arr):
    a = list(arr)
    steps = []
    n = len(a)
    for i in range(n):
        swapped = False
        for j in range(n - i - 1):
            steps.append({"action": f"Compare a[{j}]={a[j]} and a[{j+1}]={a[j+1]}",
                           "array": list(a), "compared": [j, j+1]})
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                steps.append({"action": f"Swap -> {a}", "array": list(a), "compared": [j, j+1]})
        if not swapped:
            steps.append({"action": f"Pass {i+1}: no swaps \u2014 array is sorted, stopping early.",
                           "array": list(a), "compared": []})
            break
    return {"sorted": a, "steps": steps, "comparisons": sum(1 for s in steps if "Compare" in s["action"])}


def binary_search_steps(arr, target):
    a = sorted(arr)
    if list(arr) != a:
        note = "Input was not sorted; binary search requires a sorted array, so it was sorted first."
    else:
        note = None
    lo, hi = 0, len(a) - 1
    steps = []
    found_index = -1
    while lo <= hi:
        mid = (lo + hi) // 2
        steps.append({"action": f"Check middle: a[{mid}]={a[mid]} vs target {target} (range [{lo},{hi}])",
                       "low": lo, "high": hi, "mid": mid})
        if a[mid] == target:
            steps.append({"action": f"Found {target} at index {mid}.", "low": lo, "high": hi, "mid": mid})
            found_index = mid
            break
        elif a[mid] < target:
            steps.append({"action": f"{a[mid]} < {target}, search right half.", "low": lo, "high": hi, "mid": mid})
            lo = mid + 1
        else:
            steps.append({"action": f"{a[mid]} > {target}, search left half.", "low": lo, "high": hi, "mid": mid})
            hi = mid - 1
    if found_index == -1:
        steps.append({"action": f"Search space exhausted \u2014 {target} is not in the array.",
                       "low": lo, "high": hi, "mid": None})
    return {"sorted_array": a, "found_index": found_index, "steps": steps, "note": note}
