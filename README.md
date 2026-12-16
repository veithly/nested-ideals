# Nested ideals

A small Python 3.10+ library for exact counting, random access, and uniform
sampling of prerequisite-closed selections. No dependencies.

Give each lower task a bit. These tasks are mutually independent. Each upper
task requires a prefix of lower tasks. Number the upper tasks by nondecreasing
prefix length; duplicate lengths are allowed. Bit zero is the first task.

    >>> from nested_ideals import NestedIdeals
    >>> model = NestedIdeals(3, [1, 2])
    >>> model.count
    16
    >>> model.rank(0b011, 0b11)
    13
    >>> model.unrank(13)
    (3, 3)
    >>> model.unrank(0)
    (0, 0)

For a uniform ideal, pass a uniformly random integer in the half-open interval
from zero to `model.count` to `model.unrank`. Invalid masks, missing required
tasks and out-of-bounds indices raise `ValueError`.

## Why the indexing works

With no upper tasks selected there are 2^width choices. Otherwise partition
by the greatest selected upper index j. Exactly the first prefixes[j] lower
bits are mandatory. The other lower bits and the j smaller upper bits are
free, so this group occupies 2^(width − prefixes[j] + j) consecutive ranks.
Pack the smaller upper bits at the low end within the group. An upper mask's
highest bit identifies the group for ranking; binary search identifies it
for unranking.

Construction takes O(m) arbitrary-precision operations for m upper tasks
and stores O(m) integers. Ranking uses a constant number of bit operations;
unranking uses O(log(m + 1)) comparisons. Integer sizes grow with the total
number of tasks. Recovery is exact, not a floating-point probability model.

Run `python -m unittest -q` and `python -m doctest README.md`. Tests include
every nondecreasing prefix family with at most five tasks per level, plus
randomly generated large cases. MIT licensed.
