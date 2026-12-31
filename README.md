<!-- path-sync copy -n hunterhogan -->
# humpyToolz

Typed Cython utilities for iterators, mappings, and function composition. humpyToolz is in Alpha.

<!-- === DO_NOT_EDIT: path-sync badges === -->
[![PyPI version](https://img.shields.io/pypi/v/humpyToolz)](https://pypi.org/project/humpyToolz/)
[![Python requirement](https://img.shields.io/python/required-version-toml?tomlFilePath=https%3A%2F%2Fraw.githubusercontent.com%2Fhunterhogan%2FhumpyToolz%2Fmain%2Fpyproject.toml&logo=python)](https://github.com/hunterhogan/humpyToolz/blob/main/pyproject.toml)
[![PyPI development status](https://img.shields.io/pypi/status/humpyToolz)](https://pypi.org/project/humpyToolz/)
[![PyPI typing classification](https://img.shields.io/pypi/types/humpyToolz)](https://pypi.org/project/humpyToolz/)
<!-- === OK_EDIT: path-sync badges === -->

humpyToolz is a typed fork of [cytoolz](https://github.com/pytoolz/cytoolz), the compiled version of
[toolz](https://github.com/pytoolz/toolz). To install it, see [Installation](#installation).

- **Type information:** each compiled module has a type stub, so an editor or a type checker knows the
  result of a call such as `groupby(len, names)`.
- **Familiar names:** you can import the functions of toolz by the same names, such as `curry`, `get_in`,
  and `pipe`. Some functions have a new name, such as `mapValue` for `valmap`, and the toolz name is an
  [alias](https://github.com/hunterhogan/humpyToolz/blob/main/semiotics.md#aliases).
- **More functions:** humpyToolz adds functions that test membership and order, exclude items by
  position, and find the key of a value.
- **Less code:** a function that the standard library or `more-itertools` already provides is an alias
  of that function.

humpyToolz needs Python 3.12 or later, and it depends on `more-itertools`, `optype`, and
`typing_extensions`.

## Examples

Pass a value through several functions. In `humpyToolz.curried`, a function that lacks an argument
waits for it.

```python
from humpyToolz import pipe
from humpyToolz.curried import groupby, mapValue

names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
assert pipe(names, groupby(len), mapValue(sorted)) == {
  5: ['Alice', 'Edith', 'Frank'],
  3: ['Bob', 'Dan'],
  7: ['Charlie'],
}
```

Read and change nested data. `update_in` returns a new mapping and does not change the original.

```python
from humpyToolz import get_in, update_in

order = {'customer': 'Alice', 'purchase': {'items': ['Apple', 'Orange'], 'total': 1}}
assert get_in(['purchase', 'items', 0], order) == 'Apple'

orderUpdated = update_in(order, ['purchase', 'total'], lambda total: total + 1)
assert orderUpdated['purchase']['total'] == 2
assert order['purchase']['total'] == 1
```

Use the functions that toolz does not have.

```python
from humpyToolz import between吗, exclude, reverseLookup

assert list(filter(between吗(2, 5), [1, 2, 3, 5, 8])) == [2, 3, 5]
assert list(exclude(['a', 'b', 'c', 'd'], [0, -1])) == ['b', 'c']
assert reverseLookup({'one': 1, 'two': 2}, 2) == 'two'
```

The character `吗` marks a function that answers a question with `True` or `False`.
[Lexemes and semiotics](https://github.com/hunterhogan/humpyToolz/blob/main/semiotics.md) explains the
vocabulary of the package, including the names from toolz.

## Modules

| Module                        | Contents                                                                          |
| ----------------------------- | --------------------------------------------------------------------------------- |
| `humpyToolz`                  | Every public function of the package                                              |
| `humpyToolz.curried`          | The same functions in curried form                                                |
| `humpyToolz.curried.operator` | The functions of the standard `operator` module in curried form                   |
| `humpyToolz.theTypes`         | Types for your own annotations                                                    |
| `humpyToolz.utils`            | `include_dirs`, for Cython code that uses `cimport` with humpyToolz, and `raises` |

Each function has a docstring. Use `help(humpyToolz.join)`, for example, to read one.

## Installation

```bash
pip install humpyToolz
```

[PyPI](https://pypi.org/project/humpyToolz/) has compiled wheels for 64-bit Linux and Windows and for
macOS on Apple silicon. On another platform, `pip` compiles the package, which needs a C compiler.

## Development

Agents should also read [AGENTS.md](https://github.com/hunterhogan/humpyToolz/blob/main/AGENTS.md).

```bash
pip install -e . --group development
pytest
```

The `testing` group provides the test dependencies. The `development` group includes `testing`
and adds the tools for building and development.

| Path                              | Contents                                                                                                                               |
| --------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `src/humpyToolz/*.pyx`, `*.pxd`   | Cython implementations and declarations                                                                                                |
| `src/humpyToolz/*.c`              | Generated C sources, which Git ignores                                                                                                 |
| `src/humpyToolz/*.pyi`            | Type stubs for the compiled modules                                                                                                    |
| `src/humpyToolz/curried/`         | Curried bindings and the curried `operator` module                                                                                     |
| `src/humpyToolz/_beDRY.py`        | Membership and ordering predicates, sequence filtering, and mapping utilities                                                          |
| `src/humpyToolz/_signatures.py`   | The signature checks that `curry` and `memoize` use                                                                                    |
| `src/humpyToolz/_signatureStubs/` | Generated call signatures of `builtins`, `functools`, `itertools`, and the package's compiled classes                                  |
| `factory/signatureStubs.py`       | Writes `_signatureStubs` from Python's own signatures, CPython's source and documentation, typeshed, and the package's `*.pyx` sources |
| `semiotics.md`                    | The vocabulary of the identifiers                                                                                                      |
| `tests/`                          | Checkout and installed-wheel tests                                                                                                     |

After a Cython source change, regenerate the C files and rebuild the extensions.

```bash
python -c "from Cython.Build import cythonize; cythonize('src/humpyToolz/*.pyx', force=True)"
pip install -e . --group development
pytest
```

After a change to the `__cinit__` of a compiled class, or to update typeshed, regenerate the call signatures. The
generator uses astToolkit, and CI checks its output with Python 3.14.

```bash
python factory/signatureStubs.py
```

The docstrings are the reference documentation. Rebuild the extensions after you change a docstring in a
`*.pyx` file, because `pytest` runs the examples from the compiled modules.

Pushes and pull requests run pytest on Linux, Windows, and macOS for each supported Python version. They also check
that a built wheel is complete, that `_signatureStubs` is current, and `tests/typeAssertions_*.py` with ty and pyrefly.
The Dependency Tests workflow checks the minimum supported dependency versions.

When these tests pass on `main`, a new version in `pyproject.toml` starts a GitHub release and a PyPI release. The PyPI
release workflow builds platform wheels and tests each installed wheel against the root suite.

Open work and known bugs are tracked in [GitHub issues](https://github.com/hunterhogan/humpyToolz/issues).

## Sources

humpyToolz continues the Cython and Python utilities from
[Z0Z_tools](https://github.com/hunterhogan/Z0Z_tools), and it uses code and type information from these
projects.

1. [toolz](https://github.com/pytoolz/toolz)
2. [cytoolz](https://github.com/pytoolz/cytoolz)
3. [toolz-stubs](https://github.com/mgrinshpon/toolz-stubs)
4. [cytoolz-stubs](https://github.com/OutSquareCapital/cytoolz-stubs)

<!-- === DO_NOT_EDIT: path-sync hunterhogan === -->
## My recovery

[![2011 August: Homeless since](https://img.shields.io/badge/2011_August-Homeless_since-blue?style=flat)](https://HunterThinks.com/support)
![License: CC BY-NC 4.0](https://img.shields.io/badge/license-CC%20BY--NC%204.0-blue.svg)

By law, authors retain their copyrights unless they grant exceptions. The Creative Commons Attribution-NonCommercial 4.0 International Deed outlines how you may use this work.

The restriction on commercial use (without a license) limits advantage-taking, unjust enrichment, and exploitation. You would be morally wrong if you were to enrich yourself by using this work while I am denied healthcare, housing, security of property, and the safety of my person.

To obtain and retain the right to use this work, you incur the cost of attributing the work to me. Your nominal cost might accrue as a benefit that mitigates my suffering or saves my life.
<!-- === OK_EDIT: path-sync hunterhogan === -->
