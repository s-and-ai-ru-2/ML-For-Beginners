# Verification Evidence — R37-T043

- **Tool versions:** `Python 3.14.7`
- **Inputs:** Records ['A', 'B', 'C', 'D'] with max_size=3; mutation check on returned list.
- **Expected:** Retains ['B', 'C', 'D']; mutating returned list does not alter stored memory.
- **Command:** `python3 -m unittest discover -s 7-TimeSeries/2-ARIMA/applied-labs/r37-t043 -p "test_*.py" -v`

## Actual Example Output

```
=== Worked example: Bounded conversation memory ===

Step 1: add('A') → stored: ['A']
Step 2: add('B') → stored: ['A', 'B']
Step 3: add('C') → stored: ['A', 'B', 'C']
Step 4: add('D') → stored: ['B', 'C', 'D']

Final state after adding A, B, C, D: ['B', 'C', 'D']
Expected: ['B', 'C', 'D'] — 'A' was evicted (FIFO)

After mutating returned list: ['B', 'C', 'D', 'MUTATED']
Internal state unchanged:     ['B', 'C', 'D']

NOTE: This is a teaching fixture, not a production memory system.
```

## Actual Test Output

```
test_abcd_retains_bcd (test_example.TestBoundedMemory.test_abcd_retains_bcd)
Core specification: Adding A, B, C, D retains B, C, D. ... ok
test_arrival_order_preserved (test_example.TestBoundedMemory.test_arrival_order_preserved)
Records are stored and returned in arrival order. ... ok
test_deep_copy_nested_objects (test_example.TestBoundedMemory.test_deep_copy_nested_objects)
Deep copy: nested mutable objects are isolated. ... ok
test_empty_memory (test_example.TestBoundedMemory.test_empty_memory)
A new memory with no records returns an empty list. ... ok
test_eviction_fifo (test_example.TestBoundedMemory.test_eviction_fifo)
FIFO eviction: oldest records are evicted first. ... ok
test_exactly_at_capacity (test_example.TestBoundedMemory.test_exactly_at_capacity)
Adding exactly max_size records retains all of them. ... ok
test_max_size_zero (test_example.TestBoundedMemory.test_max_size_zero)
A memory with max_size=0 never retains anything. ... ok
test_mutation_does_not_alter_memory (test_example.TestBoundedMemory.test_mutation_does_not_alter_memory)
Core specification: Mutating the returned list does not alter ... ok
test_negative_max_size_rejected (test_example.TestBoundedMemory.test_negative_max_size_rejected)
Negative max_size raises ValueError. ... ok
test_single_record (test_example.TestBoundedMemory.test_single_record)
A memory with one record returns that record. ... ok
test_wrong_eviction_would_fail (test_example.TestDeliberateFailure.test_wrong_eviction_would_fail)
If the implementation incorrectly kept A instead of evicting it, ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.000s

OK
```
