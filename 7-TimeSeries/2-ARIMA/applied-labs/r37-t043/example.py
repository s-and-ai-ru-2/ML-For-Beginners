"""
R37-T043: Bounded conversation memory — worked example with checks.

Extends 7-TimeSeries/2-ARIMA/README.md.

This module implements a bounded conversation memory that stores at most three
records in arrival order and exposes a copy to callers. This is a local
teaching fixture — not a production memory system.

The relationship to time-series: ARIMA models work with a fixed window of
historical observations. Similarly, bounded conversation memory keeps only the
most recent records, discarding older ones — illustrating the concept of a
sliding window over sequential data.
"""
import copy


class BoundedMemory:
    """
    A bounded conversation memory that retains at most `max_size` records
    in arrival order (FIFO eviction).

    Callers receive a **copy** of the stored records. Mutating the returned
    list does not alter the internal state.

    This is a teaching fixture illustrating the sliding-window concept
    from time-series analysis. It is NOT a production conversation memory
    (no persistence, no threading, no serialization).
    """

    def __init__(self, max_size: int = 3):
        if max_size < 0:
            raise ValueError(f"max_size must be non-negative, got {max_size}")
        self._max_size = max_size
        self._records: list = []

    def add(self, record) -> None:
        """Add a record (deep-copied). If at capacity, the oldest record is evicted."""
        self._records.append(copy.deepcopy(record))
        if len(self._records) > self._max_size:
            self._records.pop(0)

    def get_records(self) -> list:
        """Return a deep copy of the stored records."""
        return copy.deepcopy(self._records)

    @property
    def size(self) -> int:
        """Current number of stored records."""
        return len(self._records)

    @property
    def max_size(self) -> int:
        """Maximum capacity."""
        return self._max_size


if __name__ == "__main__":
    print("=== Worked example: Bounded conversation memory ===")
    print()

    mem = BoundedMemory(max_size=3)

    steps = ["A", "B", "C", "D"]
    for i, record in enumerate(steps, 1):
        mem.add(record)
        print(f"Step {i}: add('{record}') → stored: {mem.get_records()}")

    print()
    print(f"Final state after adding A, B, C, D: {mem.get_records()}")
    print(f"Expected: ['B', 'C', 'D'] — 'A' was evicted (FIFO)")
    print()

    # Demonstrate copy isolation
    returned = mem.get_records()
    returned.append("MUTATED")
    print(f"After mutating returned list: {returned}")
    print(f"Internal state unchanged:     {mem.get_records()}")
    print()
    print("NOTE: This is a teaching fixture, not a production memory system.")
