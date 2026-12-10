from .identity import positive, version


class Covers:
    """Causal ancestry of one revision: every dot (site, serial) it replaces.

    A revision supersedes exactly the entries on its basis read sheet and,
    transitively, everything those entries already superseded.  Revisions
    issued from the same old sheet share no ancestry and must coexist.

    Stored canonically as a per-site contiguous prefix (serials 1..end)
    plus the leftover dots, so a long unbroken chain stays a handful of
    bytes on the wire while forks remain exact.
    """

    __slots__ = ('prefix', 'extras')

    def __init__(self, prefix=(), extras=()):
        self.prefix = dict(prefix)
        self.extras = frozenset(extras)

    def __contains__(self, dot):
        site, serial = dot
        return serial <= self.prefix.get(site, 0) or dot in self.extras

    def __eq__(self, other):
        return (isinstance(other, Covers) and self.prefix == other.prefix
                and self.extras == other.extras)

    def __hash__(self):
        return hash((tuple(sorted(self.prefix.items())), self.extras))

    def __repr__(self):
        return f'Covers({sorted(self.prefix.items())}, {sorted(self.extras)})'

    def add(self, dot):
        return self.union(Covers(extras=(dot,)))

    def union(self, other):
        extras = self.extras | other.extras
        sites = set(self.prefix) | set(other.prefix)
        sites |= {site for site, _ in extras}
        prefix = {}
        for site in sites:
            end = max(self.prefix.get(site, 0), other.prefix.get(site, 0))
            while (site, end + 1) in extras:
                end += 1
            if end:
                prefix[site] = end
        extras = frozenset(dot for dot in extras if dot[1] > prefix.get(dot[0], 0))
        return Covers(prefix, extras)

    def wire(self):
        prefix = [[site, end] for site, end in sorted(self.prefix.items())]
        extras = [[site, serial] for site, serial in sorted(self.extras)]
        return prefix, extras

    @classmethod
    def read(cls, prefix, extras):
        ends = {}
        for item in prefix:
            site, end = item
            ends[positive(site)] = positive(end)
        dots = frozenset(version(item) for item in extras)
        return cls(ends, dots).union(cls())
