"""Work with iterators, mappings, and functions through typed functions that Cython compiles.

(AI generated docstring)

You can import every public function from `humpyToolz` itself, and you can import the functions of
toolz and cytoolz by their original names. `humpyToolz` adds functions that test membership and
order, exclude items by position, and look up a key by its value.

Some names are aliases of functions that already exist. `filter`, `map`, and `sorted` are the
builtins, `partial` and `reduce` come from `functools`, and `humpyToolz.itertoolz` names its aliases
of `itertools`, `heapq`, and `more_itertools`. `comp` is `compose`. In `humpyToolz.dicttoolz`, some
functions have new names, and their toolz names are aliases. For example, `valmap` is `mapValue`.

`flip` and `memoize` are curried, so you can call each one with only some of its arguments.

Modules
-------
dicttoolz
	Create new mappings from existing mappings.
functoolz
	Compose, curry, and cache functions, and pass values through them.
itertoolz
	Select, group, combine, and count the items of iterables.
recipes
	Count and partition the items of an iterable by a key.
theTypes
	Describe the types of values in the annotations of `humpyToolz`.
utils
	Compile Cython code against `humpyToolz`, and test for exceptions.

Subpackages
-----------
curried
	Import the same functions in a form that accepts some of the arguments now and the rest later.
"""
from __future__ import annotations

from builtins import filter as filter, map as map, sorted as sorted  # ruff: ignore[builtin-import-shadowing]
from functools import partial as partial, reduce as reduce
from humpyToolz import functoolz
from humpyToolz._beDRY import (
	between吗 as between吗, consecutive吗 as consecutive吗, DOTitems as DOTitems, DOTkeys as DOTkeys, DOTvalues as DOTvalues, exclude as exclude,
	reverseLookup as reverseLookup, thisHasThat吗 as thisHasThat吗, thisNotHaveThat吗 as thisNotHaveThat吗)
from humpyToolz.dicttoolz import (
	assoc as assoc, assoc_in as assoc_in, associateKeyValue as associateKeyValue, dissoc as dissoc, dissociatePile as dissociatePile,
	filterItem as filterItem, filterKey as filterKey, filterValue as filterValue, get_in as get_in, itemfilter as itemfilter,
	itemmap as itemmap, keyfilter as keyfilter, keymap as keymap, mapItem as mapItem, mapKey as mapKey, mapValue as mapValue, merge as merge,
	merge_with as merge_with, update_in as update_in, valfilter as valfilter, valmap as valmap)
from humpyToolz.functoolz import (
	apply as apply, complement as complement, compose as comp, compose as compose, compose_left as compose_left, curry as curry, do as do,
	excepts as excepts, identity as identity, juxt as juxt, pipe as pipe, thread_first as thread_first, thread_last as thread_last)
from humpyToolz.itertoolz import (
	accumulate as accumulate, concat as concat, concatv as concatv, cons as cons, count as count, diff as diff, drop as drop, first as first,
	frequencies as frequencies, get as get, groupby as groupby, interleave as interleave, interpose as interpose, isdistinct as isdistinct,
	isiterable as isiterable, iterate as iterate, join as join, last as last, mapcat as mapcat, merge_sorted as merge_sorted, nth as nth,
	partition as partition, partition_all as partition_all, peek as peek, peekn as peekn, pluck as pluck, random_sample as random_sample,
	reduceby as reduceby, remove as remove, second as second, sliding_window as sliding_window, tail as tail, take as take,
	take_nth as take_nth, topk as topk, unique as unique)
from humpyToolz.recipes import countby as countby, partitionby as partitionby
from importlib import metadata
from typing import TYPE_CHECKING

__version__: str = metadata.version('humpyToolz')

if TYPE_CHECKING:
	from humpyToolz.functoolz import flip as flip, memoize as memoize
else:
	flip = functoolz.flip = curry(functoolz.flip)
	memoize = functoolz.memoize = curry(functoolz.memoize)

from humpyToolz import curried as curried
