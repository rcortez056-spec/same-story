"""Decide which claims disagree."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Mismatch:
    kind: str
    odd: tuple  # claims whose value no other file repeats
    others: tuple  # what the other files say about the same thing


def compare(claims):
    """A value is a mismatch when no other file says it, and another file says
    something this file does not. Mentioning only some of the values is fine."""
    kinds = {}
    for claim in claims:
        kinds.setdefault(claim.kind, []).append(claim)

    found = []
    for kind, group in kinds.items():
        files_with, values_in = {}, {}
        for claim in group:
            files_with.setdefault(claim.value, set()).add(claim.file)
            values_in.setdefault(claim.file, set()).add(claim.value)
        odd = []
        for claim in group:
            mine = values_in[claim.file]
            conflict = any(values - mine for values in values_in.values())
            if conflict and len(files_with[claim.value]) == 1:
                odd.append(claim)
        if odd:
            others = tuple(c for c in group if c not in odd)
            found.append(Mismatch(kind, tuple(odd), others))
    return found
