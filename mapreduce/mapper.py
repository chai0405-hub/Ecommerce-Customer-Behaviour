#!/usr/bin/env python3
"""Generic MAPPER for Hadoop Streaming.

Usage:  mapper.py <dimension>
dimension = product | category | customer | city | payment | month

Input  (stdin) : orders.csv lines
Output (stdout): <key> TAB 1 TAB <quantity> TAB <revenue>
                 (orders, units, revenue contribution of this order line)
"""
import csv
import sys

# column positions in orders.csv
# 0 order_id, 1 customer_id, 2 product, 3 category, 4 price,
# 5 quantity, 6 order_date, 7 city, 8 payment_method
DIMENSIONS = {
    "product": lambda r: r[2],
    "category": lambda r: r[3],
    "customer": lambda r: r[1],
    "city": lambda r: r[7],
    "payment": lambda r: r[8],
    "month": lambda r: r[6][:7],      # YYYY-MM
}


def counter(name, amount):
    # Hadoop Streaming counter, visible in the job summary
    sys.stderr.write("reporter:counter:Ecommerce,%s,%d\n" % (name, amount))


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in DIMENSIONS:
        sys.stderr.write("usage: mapper.py <%s>\n" % "|".join(DIMENSIONS))
        sys.exit(2)
    key_of = DIMENSIONS[sys.argv[1]]
    good = bad = 0

    for row in csv.reader(sys.stdin):
        if not row or row[0] == "order_id":      # skip header / blank lines
            continue
        try:
            qty = int(row[5])
            revenue = float(row[4]) * qty
            key = key_of(row).strip()
            if not key:
                raise ValueError("empty key")
        except (ValueError, IndexError):
            bad += 1                             # malformed record, skip it
            continue
        good += 1
        print("%s\t1\t%d\t%.2f" % (key, qty, revenue))

    counter("GoodRows", good)
    counter("BadRows", bad)


if __name__ == "__main__":
    main()
