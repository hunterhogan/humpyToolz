# Instructions for agents

Read [README.md](README.md) first. It covers the package, tests, CI, and releases.

## Rules for any change

- Open work and known bugs are [GitHub issues](https://github.com/hunterhogan/humpyToolz/issues). Before you change
  a function, look for an open issue that names it. Record new open work as an issue, not in a file.
- Packaging configuration belongs in `pyproject.toml`. Hunter has ruled out `setup.py`.
- Derive the supported Python versions from `requires-python` in `pyproject.toml`.
- A sync tool owns the text between `DO_NOT_EDIT` and `OK_EDIT` fences in `README.md`, `pyproject.toml`, and
  other files. Edit outside the fences only, because the next sync overwrites the fenced text.

## Compiled modules

- The implementation is in `src/humpyToolz/*.pyx`, with Cython declarations in `*.pxd` and type stubs in `*.pyi`.
  Git ignores the generated `*.c` files and the built `*.so` and `*.pyd` files.
- A change to a private Cython layout in a `.pxd` file can change other generated C files, such as `recipes.c`.
  Rebuild, and test every compiled module that uses the declaration.

## Runtime contracts

- `src/humpyToolz/_signatures.py` answers the signature questions of `curry` and `memoize`. It reads the signatures of
  the callables of `builtins`, `functools`, and `itertools`, and of the package's compiled classes, such as
  `accumulate`, from `src/humpyToolz/_signatureStubs`, and asks `inspect.signature` about every other callable.
  Cython embeds no signature in a compiled class, so the package's compiled functions need no stub.
- `factory/signatureStubs.py` generates `_signatureStubs` with astToolkit from typeshed and the package's `*.pyi`
  stubs. Do not edit the generated modules. Regenerate them with Python 3.14 or later after a change to a stub or to a
  compiled class: `python factory/signatureStubs.py`.
- When the overloads of a stub answer differently from Python, as for `str`, `zip_longest`, and `excepts`, put the
  signature that Python accepts in `lookupSignaturesPython` in the generator.
- `curry` computes `_has_unknown_args` once, the first time a call raises `TypeError`, because a callable with several
  signatures has no single `_sigspec` to remember.
- `src/humpyToolz/__init__.py` wraps `flip` and `memoize` in `curry` and re-exports them, but keeps static imports
  under `TYPE_CHECKING`. Keep `comp is compose`.
- `curried/_curryFactory.py` owns the curried bindings. `curried/operator.py` curries every function of the
  standard `operator` module except the names in `boxOf_operatorNotCurried`.
- `curried/_curryHomemade.py` owns the wrappers for `merge` and `merge_with`. They delegate to the compiled
  functions and copy their docstrings. A `merge_with` reducer can return a different type from its input values.
  Check partial calls against the live runtime source and through the public import.
- `Compose` reports `humpyToolz.functoolz` as its module. Its signature combines the parameter annotations of
  its first callable with the return annotation of its last.
- Keep these behaviors when you change a Cython container or fast path:
  - `assoc_in` accepts any iterable path, including a one-shot iterator.
  - `interleave` calls `iter` on its outer input when it is constructed, and pulls each inner iterable only when
    needed, so the outer input can be infinite.
  - `getter` delegates scalar and multi-key selection to `operator.itemgetter`, and keeps the result shapes for an
    empty list selector and a one-item list selector.
  - `take`, `drop`, `take_nth`, `peekn`, and `nth` and `tail` on an iterator accept a count above `sys.maxsize`. They
    use `sys.maxsize` instead, and `limitToMaxsize` warns the caller. `nth` and `tail` give a sequence the exact count.

## Stub contracts

- When Hunter asks for an alias, its editor hover text is part of the contract. Check runtime identity, typing,
  and the hover and signature help for both names. A runtime docstring does not show what Pylance displays for a
  stubbed callable.
- `get_in`: for paths of two to four keys, the `Mapping` overloads come first, then the nested-`Sequence` overloads
  with `SupportsIndex` keys, then the `CanGetitem` overloads. With nested `CanGetitem` alone, ty infers `Unknown`
  for `dict[str, dict[str, int]]`, and neither checker resolves nested lists past two keys. Only the `Sequence`
  overloads let pyrefly resolve `list[list[int]]`.
- `update_in`: the overloads with `default: None` require `func` to accept `None`, because the compiled function
  calls `func(default)` when the path is missing. A callback that rejects `None` falls through to the
  `dict[Any, Any]` overload, so no checker reports an error.
- `assoc_in` and `update_in`: ty infers `Unknown` when the `factory` is a generic class such as `OrderedDict`.
  Pyrefly infers the class, and so does ty when the factory is a function with a declared return type. When a type
  assertion fails with this `Unknown`, check the factory before you change the stub.

### Check a stub change

CI checks `tests/typeAssertions_*.py` with ty and pyrefly. To add a permanent assertion, put it there. To explore:

1. Write a scratch `typeAssertions_*.py` at the repository root. pytest and CI do not run it.
2. Run `ty check` and `pyrefly check` on it.
3. Swap in the stub from the comparison revision, run both checkers again, and compare.
4. Delete the scratch file before you commit.

## Tests

- `pytest` runs the root `tests` directory. The release workflow copies that directory into a temporary
  workspace and runs it against each installed wheel.
- `tests/test_signatureStubs.py` needs astToolkit from the `development` group and Python 3.14 or later, and skips
  without them. The `signature-stubs` job in CI runs it. It fails when a stub changed, or when a newer
  `typeshed_client` has other signatures: run `python factory/signatureStubs.py`.
- When you compare a compiled function with `toolz`, probe sliceable inputs and iterators separately: a compiled
  function can take a separate path for sliceable inputs, as `tail` does
  ([#160](https://github.com/hunterhogan/Z0Z_tools/issues/160)).
