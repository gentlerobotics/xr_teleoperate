from typing import Optional


class EpisodeSplitter:
    """Simple idle-gap splitter placeholder. Extend as needed."""

    def __init__(self, idle_threshold_ns: int):
        self.idle_threshold_ns = idle_threshold_ns
        self._last_t_ns: Optional[int] = None

    def should_split(self, t_ns: int) -> bool:
        if self._last_t_ns is None:
            self._last_t_ns = t_ns
            return True
        gap = t_ns - self._last_t_ns
        self._last_t_ns = t_ns
        return gap > self.idle_threshold_ns


