# Plan: Add a `truncate()` utility to `stringtools`

**Issue:** #3 — Add a `truncate()` utility to `stringtools`

## Goal

Add `truncate(text, max_length, suffix="...")` as a new module
`stringtools/truncate.py`, exported from `stringtools/__init__.py` the same way
`slugify` already is, so that the whole suite in `tests/test_truncate.py`
passes. No behavior beyond what those tests specify.

## Current state (verified this session)

- `stringtools/` contains `__init__.py` and `slugify.py`. There is **no**
  `truncate.py` — this is a new file.
- `stringtools/__init__.py` is currently exactly:

```python
from .slugify import slugify

__all__ = ["slugify"]
```

- `tests/test_truncate.py` already exists and contains **7** tests. Do not
  write it; it is the specification.
- `python3 -m pytest -q tests/test_slugify.py` exits **0** (5 passed).
- `python3 -m pytest -q` on the full suite exits **2** — a collection error,
  not a test failure:

```
ImportError while importing test module '.../tests/test_truncate.py'
E   ImportError: cannot import name 'truncate' from 'stringtools'
```

That collection error is the only thing failing. Fixing it by adding the module
and the export is the whole job.

### Ignore the stale `.pyc`

`stringtools/__pycache__/truncate.cpython-313.pyc` exists even though
`truncate.py` does not. It is a leftover artifact and is **harmless** — CPython
will not import a sourceless module from `__pycache__`. Do not try to inspect,
decompile, or recover it, and do not add a cleanup step for it. Write
`truncate.py` fresh from this plan.

## Files to touch — exactly two

1. **`stringtools/truncate.py`** — new file (contents below).
2. **`stringtools/__init__.py`** — add the import and extend `__all__`.

### Do not touch

- `tests/test_truncate.py` — it is the spec; the implementation bends to it.
- `tests/test_slugify.py`, `stringtools/slugify.py`, `README.md`, `.gitignore`,
  `ISSUE.md`, `push_seed.sh`.
- Do not add any new test files.
- Do not add input validation for negative or zero `max_length`, do not add
  `None` handling, do not add a `whole_words`/`break_on_space` option, and do
  not add logging. Nothing in the issue or the suite asks for any of it.

## The change

### 1. New file `stringtools/truncate.py`

Create it with exactly these contents:

```python
"""Shorten a string to a maximum length, marking the cut with a suffix."""


def truncate(text: str, max_length: int, suffix: str = "...") -> str:
    """Shorten ``text`` to at most ``max_length`` characters.

    ``text`` is returned unchanged when it already fits. Otherwise it is cut
    short and ``suffix`` is appended, so the result is exactly ``max_length``
    characters. When ``max_length`` cannot fit ``suffix`` itself, the suffix
    truncated to ``max_length`` is returned.
    """
    if len(text) <= max_length:
        return text
    if max_length <= len(suffix):
        return suffix[:max_length]
    return text[: max_length - len(suffix)] + suffix
```

No imports are needed. The parameter must be named literally `suffix` — two
tests pass it by keyword (`suffix=">>"`, `suffix="..."`).

### 2. Edit `stringtools/__init__.py`

Make it exactly:

```python
from .slugify import slugify
from .truncate import truncate

__all__ = ["slugify", "truncate"]
```

Both lines matter: `tests/test_truncate.py` does `from stringtools import
truncate`, which needs the import. Extending `__all__` keeps the module
consistent with how `slugify` is exported, which the issue asks for explicitly.

## Why this exact form — the guard clause is load-bearing

**Do not "simplify" the three-branch body into the obvious one-liner.** The
middle guard is the only thing that makes test 7 pass, and removing it fails
*silently* rather than raising.

Writing the tempting version:

```python
return text[: max_length - len(suffix)] + suffix   # WRONG on its own
```

for `truncate("hello world", 2, suffix="...")` computes `max_length -
len(suffix)` as `2 - 3 == -1`. A negative slice bound does **not** yield an
empty string — Python slices from the *end*, so `text[:-1]` is `"hello worl"`
and the result is `'hello worl...'`, **13 characters** for a `max_length` of 2.
Verified in this session. The expected result is `".."`.

So the order is:

1. `len(text) <= max_length` → return `text` untouched. This uses `<=`, not
   `<`, so `truncate("hello", 5) == "hello"` (test 2) and the empty-string case
   `truncate("", 5) == ""` (test 6) both fall out for free with no special
   casing.
2. `max_length <= len(suffix)` → return `suffix[:max_length]`. This is the
   guard above. Here `max_length` is guaranteed non-negative in practice for the
   tested inputs, so the slice is safe.
3. Otherwise slice and append. `max_length - len(suffix)` is now guaranteed
   positive, so the slice bound can never go negative.

On the `<=` in step 2: the `max_length == len(suffix)` boundary is a **free
choice**. `<=` and `<` produce identical output there — `truncate("hello
world", 3)` gives `"..."` either way (step 2 returns `suffix[:3]`; step 3 would
return `text[:0] + "..."`). Use `<=` as written and do not spend a cycle
deliberating.

## Expected behavior per test

All seven follow from the three branches with no extra cases:

| Test | Input | Branch | Result |
|---|---|---|---|
| `test_returns_text_unchanged_when_it_fits` | `("hello", 10)` | 1 | `"hello"` |
| `test_returns_text_unchanged_at_exact_length` | `("hello", 5)` | 1 | `"hello"` |
| `test_truncates_and_appends_default_suffix` | `("hello world", 8)` | 3 | `"hello..."` |
| `test_result_never_exceeds_max_length` | `(long, 12)` | 3 | `len == 12` |
| `test_custom_suffix` | `("hello world", 7, ">>")` | 3 | `"hello>>"` |
| `test_empty_string` | `("", 5)` | 1 | `""` |
| `test_max_length_shorter_than_suffix` | `("hello world", 2, "...")` | 2 | `".."` |

## How to verify

`pytest` **is** installed and importable in this environment. Run from the repo
root:

```
python3 -m pytest -q
```

Note: the earlier spec `specs/c10542de_slugify-punctuation-fix.md` claims pytest
is not installed and mandates `uv run --with pytest python -m pytest -q`. That
claim is **stale as of this session** — `python3 -m pytest -q` was run and
worked. Use the plain command above. Only if it somehow fails with
`No module named pytest`, fall back to
`uv run --with pytest python -m pytest -q`.

Run the command **bare** — do not pipe it into `tail` or `head`. A pipeline
reports the pipe's exit status, not pytest's, which will hide a real failure.

**Success criterion:** the command exits **0** and reports **12 passed** — the
7 new `truncate` tests plus the 5 existing `slugify` tests, both counts
confirmed by collection this session. Judge by **exit status**, never by
scanning the output text for words like `error` or `failed`; those strings can
appear inside passing output.

Both existing `slugify` tests must still pass — if `slugify` breaks, something
outside this plan's two files was edited.
