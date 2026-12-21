from __future__ import annotations

from humpyToolz._signatureStubs import builtins, dicttoolz, functools, functoolz, itertools, itertoolz, recipes, utils
from types import ModuleType

lookupSignatureStubs: dict[str, ModuleType] = {
	'builtins': builtins,
	'functools': functools,
	'itertools': itertools,
	'humpyToolz.dicttoolz': dicttoolz,
	'humpyToolz.functoolz': functoolz,
	'humpyToolz.itertoolz': itertoolz,
	'humpyToolz.recipes': recipes,
	'humpyToolz.utils': utils,
}
