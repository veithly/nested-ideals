"""Exact indexing of ideals in a two-level poset with nested prerequisites."""
from bisect import bisect_right
from dataclasses import dataclass
from typing import Iterable


def _within(name: str, value: int, bound: int) -> None:
    if type(value) is not int or not 0 <= value < bound:
        raise ValueError(f"{name} must be a nonnegative integer below {bound}")


@dataclass(frozen=True, init=False)
class NestedIdeals:
    """A bijection between integers [0, count) and valid pairs of bit masks.

    There are 'width' lower tasks, ordered by index for prefix requirements.
    Lower tasks are independently selectable. An upper task at index j needs
    the lower tasks 0 through prefixes[j]-1 and nothing else. Prefixes must
    be nondecreasing. Includes the selections with no upper tasks.
    """
    width: int
    prefixes: tuple[int, ...]
    starts: tuple[int, ...]
    count: int

    def __init__(self, width: int, prefixes: Iterable[int]):
        if type(width) is not int or width < 0:
            raise ValueError("width must be a nonnegative integer")
        rules = tuple(prefixes)
        previous = 0
        base = 1 << width
        starts = []
        for j, required in enumerate(rules):
            _within("prefix", required, width + 1)
            if required < previous:
                raise ValueError("prefixes must be nondecreasing")
            previous = required
            starts.append(base)
            base += 1 << (width - required + j)
        object.__setattr__(self, "width", width)
        object.__setattr__(self, "prefixes", rules)
        object.__setattr__(self, "starts", tuple(starts))
        object.__setattr__(self, "count", base)

    def rank(self, lower: int, upper: int) -> int:
        """Encode a valid ideal, rejecting invalid masks or missing prerequisites."""
        _within("lower", lower, 1 << self.width)
        _within("upper", upper, 1 << len(self.prefixes))
        if not upper:
            return lower
        j = upper.bit_length() - 1
        required = self.prefixes[j]
        mandatory = (1 << required) - 1
        if lower & mandatory != mandatory:
            raise ValueError("a required lower task is missing")
        return self.starts[j] + ((lower >> required) << j) + upper - (1 << j)

    def unrank(self, index: int) -> tuple[int, int]:
        """Decode one rank directly, without generating earlier ideals."""
        _within("index", index, self.count)
        j = bisect_right(self.starts, index) - 1
        if j < 0:
            return index, 0
        payload = index - self.starts[j]
        required = self.prefixes[j]
        lower = ((payload >> j) << required) + (1 << required) - 1
        upper = (1 << j) + (payload & ((1 << j) - 1))
        return lower, upper
