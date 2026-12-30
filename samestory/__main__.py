import argparse
import sys

from .compare import compare
from .scan import COUNT_WORDS, scan


def _show(claim):
    return f"    {claim.value:<10} {claim.file}:{claim.line}"


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="samestory",
        description="Check that your pages agree on prices, versions and counts.",
    )
    parser.add_argument("files", nargs="+", help="two or more .md, .html or .txt files")
    parser.add_argument("--plan", action="append", default=[], metavar="NAME",
                        help="a plan name such as Team; its price must match everywhere")
    parser.add_argument("--count", action="append", default=[], metavar="WORD",
                        help="also compare numbers in front of this word, e.g. recipes")
    parser.add_argument("--ignore", action="append", default=[], metavar="VALUE",
                        help="skip a value that is not a claim, e.g. '$5'")
    args = parser.parse_args(argv)

    if len(set(args.files)) < 2:
        print("samestory: give at least two different files", file=sys.stderr)
        return 2

    claims = []
    for name in dict.fromkeys(args.files):
        try:
            with open(name, encoding="utf-8-sig") as handle:
                text = handle.read()
        except (OSError, UnicodeDecodeError) as error:
            print(f"samestory: cannot read {name}: {error}", file=sys.stderr)
            return 2
        claims += scan(name, text, COUNT_WORDS + tuple(args.count), tuple(args.plan))

    claims = [c for c in claims if c.value not in args.ignore]
    if not claims:
        print("samestory: found no prices, versions or counts to compare", file=sys.stderr)
        return 2

    mismatches = compare(claims)
    for mismatch in mismatches:
        print(f"MISMATCH  {mismatch.kind}")
        for claim in mismatch.odd:
            print(_show(claim))
        if mismatch.others:
            print("  elsewhere:")
            for claim in mismatch.others:
                print(_show(claim))
    if mismatches:
        print(f"\n{len(mismatches)} mismatch(es) found")
        return 1
    print(f"Same story: {len(claims)} claims checked, none disagree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
