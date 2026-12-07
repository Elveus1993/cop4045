"""Problem 2: LCG-based pairing, filtering, and reduction exercises.

Builds infinite random streams from rnd_gen in p1_Elveus_Edna and
applies iterators (islice, filterfalse, filter), generator
expressions, and functional combinators (map, reduce) to answer
parts (a)-(e).
"""

from functools import reduce
from itertools import filterfalse, islice

from p1_Elveus_Edna import rnd_gen


def gen_rndtup(m):
    """Yield an infinite stream of (a, b) pairs with 0 <= a <= b < m.

    Two consecutive values from rnd_gen(1, -1) are reduced mod m to
    form a pair. If the reduced pair has a > b, the two values are
    swapped so that every yielded tuple satisfies a <= b. Swapping
    (instead of discarding and redrawing) keeps the underlying stream
    random-looking and avoids a rejection loop.

    Args:
        m: Upper bound (exclusive) for each tuple component.

    Yields:
        Tuples (a, b) of ints with 0 <= a <= b < m.
    """
    g = rnd_gen(1, -1)
    while True:
        a = next(g) % m
        b = next(g) % m
        if a > b:
            a, b = b, a
        yield (a, b)


def part_b():
    """Print the first 8 tuples from gen_rndtup(10) with a+b >= 6.

    filterfalse drops items whose predicate is True, so the lambda
    returns True for the tuples we want to throw away (a+b < 6).
    """
    kept = islice(
        filterfalse(lambda t: t[0] + t[1] < 6, gen_rndtup(10)),
        8,
    )
    print("Part b:", ", ".join(f"({a},{b})" for a, b in kept))


def part_c():
    """Print the first 8 pairs with 0 <= a <= b <= 100.

    a comes from rnd_gen(1, -1) and b from rnd_gen(2, -1). Both
    streams are reduced with % 101 (so 0..100 inclusive) inside a
    generator expression before zip, then a second generator
    expression filters on a <= b.
    """
    a_gen = (x % 101 for x in rnd_gen(1, -1))
    b_gen = (x % 101 for x in rnd_gen(2, -1))
    pairs = ((a, b) for a, b in zip(a_gen, b_gen) if a <= b)
    for pair in islice(pairs, 8):
        print("Part c:", pair)


def part_d():
    """Print the first 10 numbers in 0..100 that are divisible by 13.

    map reduces each raw LCG value into 0..100 (% 101), then filter
    keeps the multiples of 13. The 0 value is intentionally kept:
    mathematically 0 = 0 * 13.
    """
    kept = islice(
        filter(
            lambda x: x % 13 == 0,
            map(lambda x: x % 101, rnd_gen(1, -1)),
        ),
        10,
    )
    print("Part d:", list(kept))


def part_e():
    """Print component-wise sum of the first 10 tuples with a+b >= 5.

    Pipeline order: gen_rndtup -> filter -> islice(10) -> map -> reduce.
    The map step normalises each tuple to (min, max); gen_rndtup
    already guarantees a <= b, but normalising here keeps part e
    correct even if gen_rndtup is changed later. reduce then folds
    every tuple into a running (sum_a, sum_b) accumulator.
    """
    kept = islice(
        filter(lambda t: t[0] + t[1] >= 5, gen_rndtup(10)),
        10,
    )
    normalised = map(lambda t: (min(t), max(t)), kept)
    total = reduce(
        lambda acc, t: (acc[0] + t[0], acc[1] + t[1]),
        normalised,
        (0, 0),
    )
    print("Part e:", total)


def _test_reduce():
    """Unit-test the reduce lambda against the handout's worked example.

    Handout example: (1,5), (2,6), (6,6), (3,5) -> (12, 22).
    This mirrors the testif pattern from Appendix A.
    """
    sample = [(1, 5), (2, 6), (6, 6), (3, 5)]
    got = reduce(
        lambda acc, t: (acc[0] + t[0], acc[1] + t[1]),
        map(lambda t: (min(t), max(t)), sample),
        (0, 0),
    )
    expected = (12, 22)
    assert got == expected, f"reduce test failed: {got} != {expected}"
    print("Reduce unit test OK:", got)


def main():
    """Run every part and the reduce unit test."""
    print("Part a (first 20 tuples from gen_rndtup(10)):")
    for t in islice(gen_rndtup(10), 20):
        print("  ", t)
    part_b()
    part_c()
    part_d()
    part_e()
    _test_reduce()


if __name__ == "__main__":
    main()