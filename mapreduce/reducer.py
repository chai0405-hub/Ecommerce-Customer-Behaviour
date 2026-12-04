#!/usr/bin/env python3
"""REDUCER (also used as COMBINER) for Hadoop Streaming.

Input  (stdin, sorted by key): <key> TAB orders TAB units TAB revenue
Output (stdout)              : <key> TAB total_orders TAB total_units TAB total_revenue

The input and output formats are identical, so the same script can safely
act as a combiner to cut down shuffle traffic.
"""
import sys


def emit(key, orders, units, revenue):
    print("%s\t%d\t%d\t%.2f" % (key, orders, units, revenue))


def main():
    current = None
    orders = units = 0
    revenue = 0.0

    for line in sys.stdin:
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 4:
            continue
        key = parts[0]
        try:
            o, u, r = int(parts[1]), int(parts[2]), float(parts[3])
        except ValueError:
            continue
        if key != current:
            if current is not None:
                emit(current, orders, units, revenue)
            current, orders, units, revenue = key, 0, 0, 0.0
        orders += o
        units += u
        revenue += r

    if current is not None:
        emit(current, orders, units, revenue)


if __name__ == "__main__":
    main()
