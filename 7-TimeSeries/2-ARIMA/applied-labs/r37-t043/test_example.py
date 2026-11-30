"""
Tests for R37-T043: Bounded conversation memory — worked example with checks.

Tests the retention policy, ordering, copy isolation, and boundary cases.
"""
import unittest
from example import BoundedMemory


class TestBoundedMemory(unittest.TestCase):
    """Test suite for bounded conversation memory."""

    def test_abcd_retains_bcd(self):
        """
        Core specification: Adding A, B, C, D retains B, C, D.
        A is evicted because the memory capacity is 3.
        """
        mem = BoundedMemory(max_size=3)
        for record in ["A", "B", "C", "D"]:
            mem.add(record)
        self.assertEqual(mem.get_records(), ["B", "C", "D"])

    def test_mutation_does_not_alter_memory(self):
        """
        Core specification: Mutating the returned list does not alter
        stored memory. get_records() returns a copy.
        """
        mem = BoundedMemory(max_size=3)
        mem.add("X")
        mem.add("Y")

        returned = mem.get_records()
        returned.append("MUTATED")
        returned[0] = "CHANGED"

        # Internal state must be unchanged
        self.assertEqual(mem.get_records(), ["X", "Y"])

    def test_arrival_order_preserved(self):
        """Records are stored and returned in arrival order."""
        mem = BoundedMemory(max_size=5)
        for r in ["first", "second", "third"]:
            mem.add(r)
        self.assertEqual(mem.get_records(), ["first", "second", "third"])

    def test_exactly_at_capacity(self):
        """Adding exactly max_size records retains all of them."""
        mem = BoundedMemory(max_size=3)
        for r in ["A", "B", "C"]:
            mem.add(r)
        self.assertEqual(mem.get_records(), ["A", "B", "C"])
        self.assertEqual(mem.size, 3)

    def test_empty_memory(self):
        """A new memory with no records returns an empty list."""
        mem = BoundedMemory(max_size=3)
        self.assertEqual(mem.get_records(), [])
        self.assertEqual(mem.size, 0)

    def test_single_record(self):
        """A memory with one record returns that record."""
        mem = BoundedMemory(max_size=3)
        mem.add("only")
        self.assertEqual(mem.get_records(), ["only"])

    def test_eviction_fifo(self):
        """FIFO eviction: oldest records are evicted first."""
        mem = BoundedMemory(max_size=2)
        mem.add(1)
        mem.add(2)
        mem.add(3)
        mem.add(4)
        self.assertEqual(mem.get_records(), [3, 4])

    def test_max_size_zero(self):
        """A memory with max_size=0 never retains anything."""
        mem = BoundedMemory(max_size=0)
        mem.add("A")
        self.assertEqual(mem.get_records(), [])

    def test_deep_copy_nested_objects(self):
        """Deep copy: nested mutable objects are isolated."""
        mem = BoundedMemory(max_size=3)
        inner = [1, 2, 3]
        mem.add(inner)
        inner.append(4)  # mutate the original
        self.assertEqual(mem.get_records(), [[1, 2, 3]])  # unchanged

    def test_negative_max_size_rejected(self):
        """Negative max_size raises ValueError."""
        with self.assertRaises(ValueError):
            BoundedMemory(max_size=-1)


class TestDeliberateFailure(unittest.TestCase):
    """Verify that a wrong result would be caught."""

    def test_wrong_eviction_would_fail(self):
        """
        If the implementation incorrectly kept A instead of evicting it,
        this test would fail.
        """
        mem = BoundedMemory(max_size=3)
        for r in ["A", "B", "C", "D"]:
            mem.add(r)
        self.assertNotIn("A", mem.get_records())
        self.assertIn("D", mem.get_records())


if __name__ == "__main__":
    unittest.main()
