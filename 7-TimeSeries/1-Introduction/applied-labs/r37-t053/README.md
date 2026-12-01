# R37-T053: Chronological evaluation split (compare two approaches)

**This is a SIMULATION / teaching fixture.** It uses small local data and trains no forecasting model.

## Lesson connection
Time series data must be evaluated in time order: the model is trained on the past and tested on the future. This fixture shows the split step and checks that no future observation leaks into training. Its simplifications stop at real forecasting: no model, no forecast origin handling, no rolling-window evaluation.

## Two approaches, identical inputs
1. Direct: sort by timestamp, then cut at floor(60% of n) and floor(80% of n) using integer arithmetic.
2. Independent: walk the sorted data and assign each item by its exact fractional position.
Tests run both on the same inputs (n = 0 to 50) and also compare against an explicit expected table.

## Run

    python3 -m unittest discover -s 7-TimeSeries/1-Introduction/applied-labs/r37-t053 -p "test_*.py" -v
    python3 7-TimeSeries/1-Introduction/applied-labs/r37-t053/example.py

## Expected-result table (observations -> train, validation, test)

- 10 -> 6, 2, 2
- 20 -> 12, 4, 4
- 5 -> 3, 1, 1
- 3 -> 1, 1, 1
- 1 -> 0, 0, 1

Shuffled input is sorted first. Duplicate timestamps raise ValueError.

## What this does NOT establish
Real forecasting accuracy, model performance, or behavior on real datasets.
