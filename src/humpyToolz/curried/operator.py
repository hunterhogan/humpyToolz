"""Use the functions of the standard `operator` module in curried form.

(AI generated docstring)

You can call a function such as `add` or `getitem` with one argument to obtain a function that waits
for the other argument. The functions that take one argument, and the classes `attrgetter` and
`itemgetter`, gain nothing from currying, so they are the objects of the standard module.
`boxOf_operatorNotCurried` names those objects.
"""
from __future__ import annotations

from humpyToolz.dicttoolz import filterKey, filterValue, mapValue
from humpyToolz.functoolz import complement, curry
from typing import TYPE_CHECKING
import operator

if TYPE_CHECKING:
	from collections.abc import Callable

boxOf_operatorNotCurried: set[str] = {
	'__abs__', '__index__', '__inv__', '__invert__', '__neg__', '__not__', '__pos__', '_abs', 'abs', 'attrgetter', 'index', 'inv',
	'invert', 'is_none', 'is_not_none', 'itemgetter', 'neg', 'not_', 'pos', 'truth',
}
"""Name each object of the standard `operator` module that this module does not curry.

(AI generated docstring)
"""

lookupOperator: dict[str, Callable[..., object]] = filterValue(callable, vars(operator))
locals().update(lookupOperator)
locals().update(mapValue(curry, filterKey(complement(boxOf_operatorNotCurried.__contains__), lookupOperator)))

del complement, curry, filterKey, filterValue, lookupOperator, mapValue, operator, TYPE_CHECKING
