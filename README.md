# same-story

![tests](https://github.com/rcortez056-spec/same-story/actions/workflows/tests.yml/badge.svg)

Do your README, website and store listing say the same thing?

You change a price or ship a new version, update one page and forget another. `same-story` reads your pages and points to the file and line that disagree.

Python 3.10+, standard library only. It reads local files, runs nothing and never goes online.

## Try it

From this repo's folder:

```bash
python -m samestory examples/README.md examples/website.html examples/listing.txt
```

```text
MISMATCH  price
    $15        examples/listing.txt:2
  elsewhere:
    $19        examples/README.md:3
    $59        examples/listing.txt:2
    $19        examples/website.html:2
    $59        examples/website.html:3
MISMATCH  version
    1.1.0      examples/listing.txt:1
  elsewhere:
    1.2.0      examples/README.md:3
    1.2.0      examples/website.html:1

2 mismatch(es) found
```

The example pages are made up, with two mistakes planted in the listing.

## Use it on your own pages

Give it two or more `.md`, `.html` or `.txt` files:

```bash
python -m samestory README.md site/index.html listing.txt --plan Personal --plan Team
```

| Option | What it does |
|---|---|
| `--plan NAME` | Ties a price to a plan name, so swapped prices are caught |
| `--count WORD` | Also compares numbers in front of this word, such as `recipes` |
| `--ignore VALUE` | Skips a value that is not a claim, such as `'$5'` |

Exit code 0 means nothing disagrees, 1 means something does, and 2 means there was nothing to compare or a file could not be read.

## What it compares

- Prices in dollars
- Versions written as `v1.2.0` or `version 1.2`
- The Python version you say is needed
- Counts of tests, demos, agents, certifications, users and downloads

A value is reported when no other file says it and another file says something this one does not. Listing only the starting price is fine.

## Honest limits

- It matches text patterns. It does not understand sentences, so an example amount can look like a price. Use `--ignore`.
- It only checks that pages agree. If they are all wrong the same way, it passes.
- Without `--plan`, two plan prices that are swapped between files pass.
- A plan name is tied to a price only when a line holds one of each.
- Code blocks, links and amounts followed by "limit", "budget" or "cap" are skipped.
- Dollars only. Screenshots and images are not read.

## Test

```bash
python -m unittest
```

## License

MIT
