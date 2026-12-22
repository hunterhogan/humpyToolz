<!-- path-sync copy -n hunterhogan -->
# humpyToolz

Typed Cython utilities for iterators, mappings, and function composition. humpyToolz is in Alpha.

```python
from humpyToolz import between吗, curry, exclude, groupby, merge, reverseLookup
from humpyToolz.curried import operator
```

humpyToolz is a typed fork of [cytoolz](https://github.com/pytoolz/cytoolz) and continues the
Cython and Python utilities from [Z0Z_tools](https://github.com/hunterhogan/Z0Z_tools).
Functions with matching maintained implementations use aliases from the standard library or
`more-itertools`.

## Installation

From the repository root, install the package and build the Cython extensions.

```bash
pip install .
```

## Development

Agents should also read [AGENTS.md](AGENTS.md).

```bash
pip install -e . --group development
pytest
```

The `testing` group provides the test dependencies. The `development` group includes `testing`
and adds the tools for building and development.

| Path | Contents |
| --- | --- |
| `src/humpyToolz/*.pyx`, `*.pxd` | Cython implementations and declarations |
| `src/humpyToolz/*.c` | Generated C sources, which Git ignores |
| `src/humpyToolz/*.pyi` | Type stubs for the compiled modules |
| `src/humpyToolz/curried/` | Curried bindings and the curried `operator` module |
| `src/humpyToolz/_beDRY.py` | Membership and ordering predicates, sequence filtering, and mapping utilities |
| `src/humpyToolz/_signatures.py` | The signature checks that `curry` and `memoize` use |
| `src/humpyToolz/_signatureStubs/` | Generated call signatures of `builtins`, `functools`, `itertools`, and the package's compiled classes |
| `factory/signatureStubs.py` | Writes `_signatureStubs` from Python's own signatures, CPython's source and documentation, typeshed, and the package's `*.pyx` sources |
| `tests/` | Checkout and installed-wheel tests |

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

Pull requests run pytest on Ubuntu for each supported Python version. They also check that `_signatureStubs`
is current, and check `tests/typeAssertions_*.py` with ty and pyrefly. The Dependency Tests workflow
checks the minimum supported dependency versions. The release workflow builds platform wheels and
tests each installed wheel against the root suite.

Open work and known bugs are tracked in [GitHub issues](https://github.com/hunterhogan/humpyToolz/issues).
Earlier reports are in [Z0Z_tools issues](https://github.com/hunterhogan/Z0Z_tools/issues).

## Sources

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
