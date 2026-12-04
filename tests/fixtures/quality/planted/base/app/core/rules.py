"""Planted-problem fixture: core logic that must not import the api layer."""


def clamp(value, low, high):
    return max(low, min(high, value))
