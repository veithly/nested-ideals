import random
import unittest
from itertools import combinations_with_replacement

from nested_ideals import NestedIdeals


class Tests(unittest.TestCase):
    def test_all_small_orders(self):
        n = 0
        for width in range(6):
            for size in range(6):
                for rules in combinations_with_replacement(range(width+1), size):
                    n += 1
                    order = NestedIdeals(width, rules)
                    valid = set()
                    for lower in range(1 << width):
                        for upper in range(1 << size):
                            ok = all(not (upper >> j & 1) or
                                     all(lower >> i & 1 for i in range(length))
                                     for j, length in enumerate(rules))
                            if ok:
                                valid.add((lower, upper))
                            else:
                                with self.assertRaises(ValueError):
                                    order.rank(lower, upper)
                    self.assertEqual(len(valid), order.count)
                    self.assertEqual(valid, {order.unrank(i) for i in range(order.count)})
                    for pair in valid:
                        self.assertEqual(order.unrank(order.rank(*pair)), pair)
        self.assertEqual(n, 923)

    def test_large(self):
        rng = random.Random(35923)
        for _ in range(500):
            width = rng.randrange(250, 2700)
            rules = sorted(rng.choices(range(width + 1), k=rng.randrange(1, 220)))
            order = NestedIdeals(width, iter(rules))
            index = rng.randrange(order.count)
            self.assertEqual(order.rank(*order.unrank(index)), index)

    def test_free_and_forced(self):
        for width in (0, 1, 17, 43):
            self.assertEqual(NestedIdeals(width, [0]*64).count, 1 << (width+64))
            self.assertEqual(NestedIdeals(width, [width]*64).count,
                             (1 << width) + (1 << 64) - 1)

    def test_invalid(self):
        for width, rules in [(-1, []), (1, [2]), (2, [1, 0]), (False, []), (2, [True])]:
            with self.assertRaises(ValueError):
                NestedIdeals(width, rules)
        o = NestedIdeals(3, [1, 2])
        for pair in ((-1, 0), (1, 4), (0, 1), (8, 0), (1, 2)):
            with self.assertRaises(ValueError):
                o.rank(*pair)
        for i in (-1, o.count, 1.0, True):
            with self.assertRaises(ValueError):
                o.unrank(i)


if __name__ == "__main__":
    unittest.main()
