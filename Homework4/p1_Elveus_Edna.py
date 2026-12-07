"""Linear congruential generator: RndSeq class and rnd_gen generator.

Implements the LCG
    X(n+1) = (a * X(n) + c) mod m
with m = 2**32, a = 22695477, c = 1.
"""

M = 2 ** 32
A = 22695477
C = 1


class RndSeq:
    """Iterator over an LCG sequence.

    Args:
        x0: Seed (initial value) for the sequence.
        n: Number of values to generate. If n < 0 the sequence is
            infinite; if n == 0 no values are produced.
    """

    def __init__(self, x0, n):
        self._x = x0
        self._n = n
        self._count = 0

    def __iter__(self):
        """Return this iterator.

        Returns:
            The RndSeq instance itself.
        """
        return self

    def __next__(self):
        """Produce the next LCG value.

        Returns:
            The next integer in the sequence.

        Raises:
            StopIteration: When n >= 0 values have already been
                generated.
        """
        if 0 <= self._n <= self._count:
            raise StopIteration
        self._x = (A * self._x + C) % M
        self._count += 1
        return self._x


def rnd_gen(x0, n):
    """Yield an LCG sequence.

    Args:
        x0: Seed (initial value) for the sequence.
        n: Number of values to yield. If n < 0 the sequence is
            infinite; if n == 0 nothing is yielded.

    Yields:
        The next integer in the sequence.
    """
    x = x0
    count = 0
    while n < 0 or count < n:
        x = (A * x + C) % M
        yield x
        count += 1


def main():
    """Print the first 10 values for seed 2 from both interfaces."""
    from_class = list(RndSeq(2, 10))
    from_gen = list(rnd_gen(2, 10))
    print("RndSeq(2, 10):")
    print(" ", from_class)
    print("rnd_gen(2, 10):")
    print(" ", from_gen)
    print("Identical:", from_class == from_gen)


if __name__ == "__main__":
    main()