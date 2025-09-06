import time


def now_ns() -> int:
    return time.time_ns()


def seconds_to_ns(seconds: float) -> int:
    return int(seconds * 1e9)


