# cython: embedsignature=True
# cython: freethreading_compatible=True
# cython: language_level=3
"""Select, group, combine, and count the items of iterables.

(AI generated docstring)

You can use most of these functions with any iterable, including an iterator that has no end. The name
`seq` of a parameter comes from toolz, and it doesn't mean that the function needs a `Sequence`.

Some names are aliases of functions that already exist. Their documentation belongs to the package
that defines them.

Contents
--------
Selecting functions
	drop
		Iterate over the items after the first `n` items.
	first
		Get the first item.
	get
		Get an item, or several items, by index or key.
	last
		Get the last item.
	nth
		Get the item at a zero-based position.
	peek
		Get the first item without losing it from the iterable.
	peekn
		Get the first `n` items without losing them from the iterable.
	pluck
		Get an item, or several items, from each item by index or key.
	random_sample
		Iterate over randomly selected items.
	second
		Get the second item.
	tail
		Get the last `n` items.
	take
		Iterate over the first `n` items.
	take_nth
		Iterate over the first item and every `n`th item after it.
	topk
		Get the `k` largest items.

Grouping and reducing functions
	accumulate
		Iterate over the intermediate results of a reduction.
	frequencies
		Count each distinct item.
	groupby
		Collect the items that share a key.
	partition
		Divide an iterable into tuples of the same length.
	partition_all
		Divide an iterable into tuples, of which the last can be shorter.
	reduceby
		Reduce the items that share a key.
	sliding_window
		Iterate over overlapping tuples of consecutive items.

Combining functions
	cons
		Put one item before an iterable.
	diff
		Compare the aligned items of iterables.
	interleave
		Take one item at a time from each iterable.
	join
		Pair the items of two iterables that share a key.
	mapcat
		Apply a function that makes iterables, and join the results.

Testing functions
	isiterable
		Test whether an object is iterable.

Aliases
	concat
		`itertools.chain.from_iterable`
	concatv
		`itertools.chain`
	count
		`more_itertools.ilen`
	interpose
		`more_itertools.intersperse`
	isdistinct
		`more_itertools.all_unique`
	iterate
		`more_itertools.iterate`
	merge_sorted
		`heapq.merge`
	remove
		`itertools.filterfalse`
	unique
		`more_itertools.unique_everseen`
"""
from cpython.dict cimport PyDict_GetItemWithError, PyDict_SetItem
from cpython.list cimport PyList_Append, PyList_GET_ITEM, PyList_GET_SIZE
from cpython.mapping cimport PyMapping_Check
from cpython.object cimport PyObject_RichCompareBool, Py_NE
from cpython.ref cimport PyObject, Py_INCREF
from cpython.sequence cimport PySequence_Check
from cpython.set cimport PySet_Add
from cpython.tuple cimport PyTuple_GET_ITEM, PyTuple_New, PyTuple_SET_ITEM
from cpython.unicode cimport PyUnicode_CheckExact

import collections.abc
import heapq
import more_itertools
from heapq import merge as merge_sorted
from itertools import chain as concatv, filterfalse as remove
from more_itertools import all_unique as isdistinct, ilen as count, intersperse as interpose, iterate, unique_everseen as unique
import itertools
import operator
import sys
import warnings
from humpyToolz import utils

# cdef aliases to eliminate global lookups
cdef object deque = collections.deque
cdef object Mapping = collections.abc.Mapping
del collections

cdef object heapify = heapq.heapify
cdef object heapreplace = heapq.heapreplace
del heapq

cdef object chain = itertools.chain
cdef object batched = itertools.batched
cdef object islice = itertools.islice
cdef object zip_longest = itertools.zip_longest
del itertools

cdef object index = operator.index
cdef object itemgetter = operator.itemgetter
del operator

cdef object maxsize = sys.maxsize
del sys

cdef object warn = warnings.warn
del warnings

cdef object no_default = utils.no_default
del utils

cdef inline bint isSentinel(object value, str sentinel):
	"""Return `True` for `sentinel` and for a `str` equal to it, such as an unpickled copy, and `False` for every other type."""
	return PyUnicode_CheckExact(value) and <str>value == sentinel

cdef inline object limitToMaxsize(object n):
	"""I use this to replace a count that is too large for Python's iterators with `sys.maxsize`.

	(AI generated docstring)

	`itertools.islice` and `collections.deque` raise an exception for a count above `sys.maxsize`. No
	iterator can reach that count in practice, so I count to `sys.maxsize` instead, and I warn the
	caller. A compiled function has no Python frame, so the warning names the line of Python code that
	called the public function.

	Parameters
	----------
	n : int
		Count to limit. The caller converts it to `int` first.

	Returns
	-------
	n : int
		The supplied count, or `sys.maxsize` when the count is larger.

	Warns
	-----
	UserWarning
		`n` is larger than `sys.maxsize`.
	"""
	if maxsize < n:
		message: str = f"I received `{n = }`, but I cannot count higher than `sys.maxsize`, so I used {maxsize} instead."
		warn(message, UserWarning)
		return maxsize
	return n

__all__ = ['remove', 'accumulate', 'groupby', 'merge_sorted', 'interleave',
		   'unique', 'isiterable', 'isdistinct', 'take', 'drop', 'take_nth',
		   'first', 'second', 'nth', 'last', 'get', 'concat', 'concatv',
		   'mapcat', 'cons', 'interpose', 'frequencies', 'reduceby', 'iterate',
		   'sliding_window', 'partition', 'partition_all', 'count', 'pluck',
		   'join', 'tail', 'diff', 'topk', 'peek', 'peekn', 'random_sample']

cpdef object identity(object x):
	"""Obtain `x` unchanged.

	(AI generated docstring)
	"""
	return x

cdef class accumulate:
	"""Repeatedly apply binary function to a sequence, accumulating results

	>>> from operator import add, mul
	>>> list(accumulate(add, [1, 2, 3, 4, 5]))
	[1, 3, 6, 10, 15]
	>>> list(accumulate(mul, [1, 2, 3, 4, 5]))
	[1, 2, 6, 24, 120]

	Accumulate is similar to ``reduce`` and is good for making functions like
	cumulative sum:

	>>> from functools import partial, reduce
	>>> sum = partial(reduce, add)
	>>> cumsum = partial(accumulate, add)

	Accumulate also takes an optional argument that will be used as the first
	value. This is similar to reduce.

	>>> list(accumulate(add, [1, 2, 3], -1))
	[-1, 0, 2, 5]
	>>> list(accumulate(add, [], 1))
	[1]

	See Also
	--------
		itertools.accumulate :  In standard itertools for Python 3.2+
	"""
	def __cinit__(self, object binop, object seq, object initial='__no__default__'):
		self.binop = binop
		self.iter_seq = iter(seq)
		self.result = self  # sentinel
		self.initial = initial

	def __iter__(self):
		return self

	def __next__(self):
		if self.result is self:
			if not isSentinel(self.initial, no_default):
				self.result = self.initial
			else:
				self.result = next(self.iter_seq)
		else:
			self.result = self.binop(self.result, next(self.iter_seq))
		return self.result

cdef inline object _groupby_core(dict d, object key, object item):
	"""I use this to append `item` to the `list` at `key` in `d`.

	(AI generated docstring)

	The first item of a key makes the `list`.
	"""
	cdef PyObject *obj = PyDict_GetItemWithError(d, key)
	if obj is NULL:
		val = []
		PyList_Append(val, item)
		PyDict_SetItem(d, key, val)
	else:
		PyList_Append(<object>obj, item)

cpdef dict groupby(object key, object seq):
	"""Group a collection by a key function

	>>> names = ['Alice', 'Bob', 'Charlie', 'Dan', 'Edith', 'Frank']
	>>> groupby(len, names)  # doctest: +SKIP
	{3: ['Bob', 'Dan'], 5: ['Alice', 'Edith', 'Frank'], 7: ['Charlie']}

	>>> iseven = lambda x: x % 2 == 0
	>>> groupby(iseven, [1, 2, 3, 4, 5, 6, 7, 8])  # doctest: +SKIP
	{False: [1, 3, 5, 7], True: [2, 4, 6, 8]}

	Non-callable keys imply grouping on a member.

	>>> groupby(
	...     'gender', [{'name': 'Alice', 'gender': 'F'}, {'name': 'Bob', 'gender': 'M'}, {'name': 'Charlie', 'gender': 'M'}]
	... )  # doctest:+SKIP
	{'F': [{'gender': 'F', 'name': 'Alice'}],
	 'M': [{'gender': 'M', 'name': 'Bob'},
		   {'gender': 'M', 'name': 'Charlie'}]}

	Not to be confused with ``itertools.groupby``

	See Also
	--------
		countby
	"""
	cdef dict d = {}
	cdef object item, keyval
	cdef Py_ssize_t i, N
	if callable(key):
		for item in seq:
			keyval = key(item)
			_groupby_core(d, keyval, item)
	elif isinstance(key, list):
		N = PyList_GET_SIZE(key)
		for item in seq:
			keyval = PyTuple_New(N)
			for i in range(N):
				val = <object>PyList_GET_ITEM(key, i)
				val = item[val]
				Py_INCREF(val)
				PyTuple_SET_ITEM(keyval, i, val)
			_groupby_core(d, keyval, item)
	else:
		for item in seq:
			keyval = item[key]
			_groupby_core(d, keyval, item)
	return d

cdef class interleave:
	"""Interleave a sequence of sequences

	>>> list(interleave([[1, 2], [3, 4]]))
	[1, 3, 2, 4]

	>>> ''.join(interleave(('ABC', 'XY')))
	'AXBYC'

	Both the individual sequences and the sequence of sequences may be infinite

	Returns a lazy iterator
	"""
	def __cinit__(self, seqs):
		self.iters = map(iter, seqs)
		self.newiters = []

	def __iter__(self):
		return self

	def __next__(self):
		cdef object val, item

		val = next(self.iters, self)
		if val is self:
			self.iters = iter(self.newiters)
			self.newiters = []
			val = next(self.iters)
		item = next(val, self)

		while item is self:
			val = next(self.iters, self)
			if val is self:
				self.iters = iter(self.newiters)
				self.newiters = []
				val = next(self.iters)
			item = next(val, self)

		PyList_Append(self.newiters, val)
		return item

cpdef object isiterable(object x):
	"""Is x iterable?

	>>> isiterable([1, 2, 3])
	True
	>>> isiterable('abc')
	True
	>>> isiterable(5)
	False
	"""
	try:
		iter(x)
		return True
	except TypeError:
		pass
	return False

cpdef object take(object n, object seq):
	"""The first n elements of a sequence

	(AI generated docstring)

	You can use the result as an iterator. It reads `seq` only as you request items, and it stops
	early if `seq` has fewer than `n` items.

	Parameters
	----------
	n : int
		Number of items to take.
	seq : Iterable[T]
		Items to select from.

	Returns
	-------
	itemsFirst : Iterator[T]
		The first `n` items of `seq`.

	Raises
	------
	ValueError
		`n` is negative.

	Warns
	-----
	UserWarning
		`n` is larger than `sys.maxsize`. The function uses `sys.maxsize` instead.

	See Also
	--------
	`drop`
		Select the items that `take` leaves out.
	`tail`
		Select items from the end.

	Examples
	--------
	>>> list(take(2, [10, 20, 30, 40, 50]))
	[10, 20]
	"""
	return islice(seq, limitToMaxsize(index(n)))

cpdef object tail(object n, object seq):
	"""The last n elements of a sequence

	(AI generated docstring)

	You can get the last items in the type of `seq` when `seq` supports slicing, as `list`, `str`, and
	`range` do. For any other iterable, you get a `tuple`, and the function reads every item, so an
	iterator without an end never returns. A `Mapping` gives a `tuple` of its last keys.

	Parameters
	----------
	n : int
		Number of items to get. If `seq` has fewer items, you get all of them.
	seq : Iterable[T]
		Items to select from.

	Returns
	-------
	itemsLast : Sequence[T]
		The last `n` items of `seq`: a slice of `seq` if it supports slicing; otherwise, a `tuple`.

	Raises
	------
	ValueError
		`n` is negative and `seq` does not support slicing. With a negative `n`, a slice is empty.

	Warns
	-----
	UserWarning
		`n` is larger than `sys.maxsize` and `seq` does not support slicing. The function uses
		`sys.maxsize` instead.

	See Also
	--------
	`drop`
		Select every item after the first items.
	`take`
		Select items from the beginning.

	Examples
	--------
	>>> tail(2, [10, 20, 30, 40, 50])
	[40, 50]
	"""
	n = index(n)
	if PySequence_Check(seq) and PyMapping_Check(seq) and not isinstance(seq, Mapping):
		return seq[max(0, len(seq) - n):]
	return tuple(deque(seq, limitToMaxsize(max(-1, n))))

cpdef object drop(object n, object seq):
	"""The sequence following the first n elements

	(AI generated docstring)

	You can use the result as an iterator. It reads and discards the first `n` items when you request
	the first item.

	Parameters
	----------
	n : int
		Number of items to leave out. If `seq` has fewer items, the result is empty.
	seq : Iterable[T]
		Items to select from.

	Returns
	-------
	itemsRemaining : Iterator[T]
		The items of `seq` after the first `n` items.

	Raises
	------
	ValueError
		`n` is negative.

	Warns
	-----
	UserWarning
		`n` is larger than `sys.maxsize`. The function uses `sys.maxsize` instead.

	See Also
	--------
	`take`
		Select the items that `drop` leaves out.
	`tail`
		Select a number of items from the end.

	Examples
	--------
	>>> list(drop(2, [10, 20, 30, 40, 50]))
	[30, 40, 50]
	"""
	return islice(seq, limitToMaxsize(index(n)), None)

cpdef object take_nth(object n, object seq):
	"""Every nth item in seq

	(AI generated docstring)

	You can use the result as an iterator. It always starts with the first item of `seq`.

	Parameters
	----------
	n : int
		Distance between the positions of the selected items. With `n = 1`, you get every item.
	seq : Iterable[T]
		Items to select from.

	Returns
	-------
	itemsNth : Iterator[T]
		The items of `seq` at the positions 0, `n`, 2 × `n`, and so on.

	Raises
	------
	ValueError
		`n` is less than 1.

	Warns
	-----
	UserWarning
		`n` is larger than `sys.maxsize`. The function uses `sys.maxsize` instead.

	Examples
	--------
	>>> list(take_nth(2, [10, 20, 30, 40, 50]))
	[10, 30, 50]
	"""
	return islice(seq, 0, None, limitToMaxsize(index(n)))

cpdef object first(object seq):
	"""The first element in a sequence

	>>> first('ABC')
	'A'
	"""
	return next(iter(seq))

cpdef object second(object seq):
	"""The second element in a sequence

	>>> second('ABC')
	'B'
	"""
	seq = iter(seq)
	next(seq)
	return next(seq)

cpdef object nth(object n, object seq):
	"""The nth element in a sequence

	(AI generated docstring)

	You can index any iterable. A sequence gets `n` as an ordinary index, so a negative `n` counts
	from the end. For any other iterable, the function reads and discards the first `n` items. A
	`Mapping` gives its keys, not its values.

	Parameters
	----------
	n : int
		Zero-based position of the item.
	seq : Iterable[T]
		Items to select from.

	Returns
	-------
	item : T
		The item of `seq` at position `n`.

	Raises
	------
	IndexError
		`seq` is a sequence, and it has no item at position `n`.
	StopIteration
		`seq` is not a sequence, and it has no item at position `n`.
	ValueError
		`seq` is not a sequence, and `n` is negative.

	Warns
	-----
	UserWarning
		`seq` is not a sequence, and `n` is larger than `sys.maxsize`. The function uses `sys.maxsize`
		instead.

	Examples
	--------
	>>> nth(1, 'ABC')
	'B'
	"""
	cdef Py_ssize_t i
	n = index(n)
	if PySequence_Check(seq) and not isinstance(seq, Mapping):
		return seq[n]
	if n < 0:
		raise ValueError('"n" must be positive when indexing an iterator')
	i = limitToMaxsize(n)
	seq = iter(seq)
	while i > 0:
		i -= 1
		next(seq)
	return next(seq)

cpdef object last(object seq):
	"""The last element in a sequence

	>>> last('ABC')
	'C'
	"""
	if PySequence_Check(seq) and not isinstance(seq, Mapping):
		return seq[-1]
	return deque(seq, 1)[0]

cpdef object rest(object seq):
	"""Iterate over every item of `seq` except the first.

	(AI generated docstring)
	"""
	return islice(seq, 1, None)

cdef tuple _get_exceptions = (IndexError, KeyError, TypeError)
cdef tuple _get_list_exc = (IndexError, KeyError)

cpdef object get(object ind, object seq, object default='__no__default__'):
	"""Get element in a sequence or dict

	Provides standard indexing

	>>> get(1, 'ABC')  # Same as 'ABC'[1]
	'B'

	Pass a list to get multiple values

	>>> get([1, 2], 'ABC')  # ('ABC'[1], 'ABC'[2])
	('B', 'C')

	Works on any value that supports indexing/getitem
	For example here we see that it works with dictionaries

	>>> phonebook = {'Alice': '555-1234', 'Bob': '555-5678', 'Charlie': '555-9999'}
	>>> get('Alice', phonebook)
	'555-1234'

	>>> get(['Alice', 'Bob'], phonebook)
	('555-1234', '555-5678')

	Provide a default for missing values

	>>> get(['Alice', 'Dennis'], phonebook, None)
	('555-1234', None)

	See Also
	--------
		pluck
	"""
	cdef Py_ssize_t i
	cdef object val
	cdef tuple result
	if isinstance(ind, list):
		i = PyList_GET_SIZE(ind)
		result = PyTuple_New(i)
		# List of indices, no default
		if isSentinel(default, no_default):
			for i, val in enumerate(ind):
				val = seq[val]
				Py_INCREF(val)
				PyTuple_SET_ITEM(result, i, val)
			return result

		# List of indices with default
		for i, val in enumerate(ind):
			#=SIN= try/except: the documented contract puts `default` in place of each item that indexing does not find.
			try:
				val = seq[val]
			except _get_list_exc:
				val = default
			Py_INCREF(val)
			PyTuple_SET_ITEM(result, i, val)
		return result

	if isSentinel(default, no_default):
		return seq[ind]
	#=SIN= try/except: the documented contract returns `default` when indexing does not find `ind`.
	try:
		return seq[ind]
	except _get_exceptions:
		return default

concat = chain.from_iterable

cpdef object mapcat(object func, object seqs):
	"""Apply func to each sequence in seqs, concatenating results.

	>>> list(mapcat(lambda s: [c.upper() for c in s], [['a', 'b'], ['c', 'd', 'e']]))
	['A', 'B', 'C', 'D', 'E']
	"""
	return concat(map(func, seqs))

cpdef object cons(object el, object seq):
	"""Add el to beginning of (possibly infinite) sequence seq.

	>>> list(cons(1, [2, 3]))
	[1, 2, 3]
	"""
	return chain((el,), seq)

cpdef dict frequencies(object seq):
	"""Find number of occurrences of each value in seq

	>>> frequencies(['cat', 'cat', 'ox', 'pig', 'pig', 'cat'])  # doctest: +SKIP
	{'cat': 3, 'ox': 1, 'pig': 2}

	See Also
	--------
		countby
		groupby
	"""
	cdef dict d = {}
	cdef PyObject *obj
	cdef Py_ssize_t val
	for item in seq:
		obj = PyDict_GetItemWithError(d, item)
		if obj is NULL:
			d[item] = 1
		else:
			val = <object>obj
			d[item] = val + 1
	return d

cdef inline object _reduceby_core(dict d, object key, object item, object binop,
								object init, bint skip_init, bint call_init):
	"""I use this to combine `item` with the value at `key` in `d`.

	(AI generated docstring)

	The first item of a key has no value to combine with. With `skip_init`, that item becomes the
	value. Otherwise, I combine it with `init`, or with the result of `init()` when `call_init` is
	true.
	"""
	cdef PyObject *obj = PyDict_GetItemWithError(d, key)
	if obj is not NULL:
		PyDict_SetItem(d, key, binop(<object>obj, item))
	elif skip_init:
		PyDict_SetItem(d, key, item)
	elif call_init:
		PyDict_SetItem(d, key, binop(init(), item))
	else:
		PyDict_SetItem(d, key, binop(init, item))

cpdef dict reduceby(object key, object binop, object seq, object init='__no__default__'):
	"""Perform a simultaneous groupby and reduction

	The computation:

	>>> result = reduceby(key, binop, seq, init)  # doctest: +SKIP

	is equivalent to the following:

	>>> def reduction(group):  # doctest: +SKIP
	...     return reduce(binop, group, init)  # doctest: +SKIP

	>>> groups = groupby(key, seq)  # doctest: +SKIP
	>>> result = mapValue(reduction, groups)  # doctest: +SKIP

	But the former does not build the intermediate groups, allowing it to
	operate in much less space.  This makes it suitable for larger datasets
	that do not fit comfortably in memory

	The ``init`` keyword argument is the default initialization of the
	reduction.  This can be either a constant value like ``0`` or a callable
	like ``lambda : 0`` as might be used in ``defaultdict``.

	Simple Examples
	---------------

	>>> from operator import add, mul
	>>> iseven = lambda x: x % 2 == 0

	>>> data = [1, 2, 3, 4, 5]

	>>> reduceby(iseven, add, data)  # doctest: +SKIP
	{False: 9, True: 6}

	>>> reduceby(iseven, mul, data)  # doctest: +SKIP
	{False: 15, True: 8}

	Complex Example
	---------------

	>>> projects = [
	...     {'name': 'build roads', 'state': 'CA', 'cost': 1000000},
	...     {'name': 'fight crime', 'state': 'IL', 'cost': 100000},
	...     {'name': 'help farmers', 'state': 'IL', 'cost': 2000000},
	...     {'name': 'help farmers', 'state': 'CA', 'cost': 200000},
	... ]

	>>> reduceby(
	...     'state',  # doctest: +SKIP
	...     lambda acc, x: acc + x['cost'],
	...     projects,
	...     0,
	... )
	{'CA': 1200000, 'IL': 2100000}

	Example Using ``init``
	----------------------

	>>> def set_add(s, i):
	...     s.add(i)
	...     return s

	>>> reduceby(iseven, set_add, [1, 2, 3, 4, 1, 2, 3], set)  # doctest: +SKIP
	{True:  set([2, 4]),
	 False: set([1, 3])}
	"""
	cdef dict d = {}
	cdef object item, keyval
	cdef Py_ssize_t i, N
	cdef bint skip_init = isSentinel(init, no_default)
	cdef bint call_init = callable(init)
	if callable(key):
		for item in seq:
			keyval = key(item)
			_reduceby_core(d, keyval, item, binop, init, skip_init, call_init)
	elif isinstance(key, list):
		N = PyList_GET_SIZE(key)
		for item in seq:
			keyval = PyTuple_New(N)
			for i in range(N):
				val = <object>PyList_GET_ITEM(key, i)
				val = item[val]
				Py_INCREF(val)
				PyTuple_SET_ITEM(keyval, i, val)
			_reduceby_core(d, keyval, item, binop, init, skip_init, call_init)
	else:
		for item in seq:
			keyval = item[key]
			_reduceby_core(d, keyval, item, binop, init, skip_init, call_init)
	return d

cpdef object sliding_window(object n, object seq):
	"""A sequence of overlapping subsequences

	(AI generated docstring)

	This function creates a sliding window suitable for transformations like sliding means /
	smoothing.

	Parameters
	----------
	n : int
		Number of items in each window.
	seq : Iterable[T]
		Items to select from.

	Returns
	-------
	windows : Iterator[tuple[T, ...]]
		Each group of `n` consecutive items, in order. If `seq` has fewer than `n` items, the result
		is empty.

	Raises
	------
	ValueError
		`n` is less than 1.

	Warns
	-----
	UserWarning
		`n` is larger than `sys.maxsize`. The function uses `sys.maxsize` instead.

	See Also
	--------
	`partition`
		Divide `seq` into groups that don't overlap.

	Examples
	--------
	>>> list(sliding_window(2, [1, 2, 3, 4]))
	[(1, 2), (2, 3), (3, 4)]

	>>> mean = lambda seq: float(sum(seq)) / len(seq)
	>>> list(map(mean, sliding_window(2, [1, 2, 3, 4])))
	[1.5, 2.5, 3.5]
	"""
	return more_itertools.sliding_window(seq, limitToMaxsize(index(n)))

no_pad = '__no__pad__'
"""Mark the absence of `pad` in a call to `partition`.

(AI generated docstring)
"""

cpdef object partition(Py_ssize_t n, object seq, object pad='__no__pad__'):
	"""Partition sequence into tuples of length n

	(AI generated docstring)

	If the length of `seq` is not evenly divisible by `n`, the final tuple is dropped if `pad` is not
	specified, or filled to length `n` by `pad`.

	Parameters
	----------
	n : int
		Number of items in each tuple. If `n` is less than 1, the result is empty.
	seq : Iterable[T]
		Items to divide.
	pad : Value
		Value that fills the final tuple. `None` is a valid value. If you omit `pad`, the result
		leaves out the items that don't fill a tuple.

	Returns
	-------
	partitions : Iterator[tuple[T | Value, ...]]
		Consecutive items of `seq`, in tuples of length `n`.

	Raises
	------
	OverflowError
		`n` is larger than `sys.maxsize`.

	See Also
	--------
	`partition_all`
		Keep the items that don't fill a tuple, without padding.
	`sliding_window`
		Obtain groups that overlap.

	Examples
	--------
	>>> list(partition(2, [1, 2, 3, 4]))
	[(1, 2), (3, 4)]

	>>> list(partition(2, [1, 2, 3, 4, 5]))
	[(1, 2), (3, 4)]

	>>> list(partition(2, [1, 2, 3, 4, 5], pad=None))
	[(1, 2), (3, 4), (5, None)]
	"""
	args = [iter(seq)] * n
	if isSentinel(pad, '__no__pad__'):
		return zip(*args)
	else:
		return zip_longest(*args, fillvalue=pad)

cpdef object partition_all(Py_ssize_t n, object seq):
	"""Partition all elements of sequence into tuples of length at most n

	(AI generated docstring)

	The final tuple may be shorter to accommodate extra elements.

	Parameters
	----------
	n : int
		Number of items in each tuple except the last.
	seq : Iterable[T]
		Items to divide.

	Returns
	-------
	partitions : Iterator[tuple[T, ...]]
		Consecutive items of `seq`, in tuples of length `n` or, for the final tuple, at most `n`.

	Raises
	------
	OverflowError
		`n` is larger than `sys.maxsize`.
	ValueError
		`n` is less than 1.

	See Also
	--------
	`partition`
		Obtain only tuples of length `n`.

	Examples
	--------
	>>> list(partition_all(2, [1, 2, 3, 4]))
	[(1, 2), (3, 4)]

	>>> list(partition_all(2, [1, 2, 3, 4, 5]))
	[(1, 2), (3, 4), (5,)]
	"""
	return batched(seq, n)

cdef class _pluck_index:
	"""I use this to `pluck` one index or key.

	(AI generated docstring)
	"""
	def __cinit__(self, object ind, object seqs):
		self.ind = ind
		self.iterseqs = iter(seqs)

	def __iter__(self):
		return self

	def __next__(self):
		val = next(self.iterseqs)
		return val[self.ind]

cdef class _pluck_index_default:
	"""I use this to `pluck` one index or key, with a default for a missing item.

	(AI generated docstring)
	"""
	def __cinit__(self, object ind, object seqs, object default):
		self.ind = ind
		self.iterseqs = iter(seqs)
		self.default = default

	def __iter__(self):
		return self

	def __next__(self):
		cdef object val
		val = next(self.iterseqs)
		#=SIN= try/except: the documented contract yields `default` when indexing does not find `ind`.
		try:
			return val[self.ind]
		except _get_exceptions:
			return self.default

cdef class _pluck_list:
	"""I use this to `pluck` a `list` of indices or keys.

	(AI generated docstring)
	"""
	def __cinit__(self, list ind not None, object seqs):
		self.ind = ind
		self.iterseqs = iter(seqs)
		self.n = len(ind)

	def __iter__(self):
		return self

	def __next__(self):
		cdef Py_ssize_t i
		cdef tuple result
		cdef object val, seq
		seq = next(self.iterseqs)
		result = PyTuple_New(self.n)
		for i, val in enumerate(self.ind):
			val = seq[val]
			Py_INCREF(val)
			PyTuple_SET_ITEM(result, i, val)
		return result

cdef class _pluck_list_default:
	"""I use this to `pluck` a `list` of indices or keys, with a default for each missing item.

	(AI generated docstring)
	"""
	def __cinit__(self, list ind not None, object seqs, object default):
		self.ind = ind
		self.iterseqs = iter(seqs)
		self.default = default
		self.n = len(ind)

	def __iter__(self):
		return self

	def __next__(self):
		cdef Py_ssize_t i
		cdef object val, seq
		cdef tuple result
		seq = next(self.iterseqs)
		result = PyTuple_New(self.n)
		for i, val in enumerate(self.ind):
			#=SIN= try/except: the documented contract puts `default` in place of each item that indexing does not find.
			try:
				val = seq[val]
			except _get_list_exc:
				val = self.default
			Py_INCREF(val)
			PyTuple_SET_ITEM(result, i, val)
		return result

cpdef object pluck(object ind, object seqs, object default='__no__default__'):
	"""Plucks an element or several elements from each item in a sequence.

	``pluck`` maps ``itertoolz.get`` over a sequence and returns one or more
	elements of each item in the sequence.

	This is equivalent to running `map(curried.get(ind), seqs)`

	``ind`` can be either a single string/index or a list of strings/indices.
	``seqs`` should be sequence containing sequences or dicts.

	e.g.

	>>> data = [{'id': 1, 'name': 'Cheese'}, {'id': 2, 'name': 'Pies'}]
	>>> list(pluck('name', data))
	['Cheese', 'Pies']
	>>> list(pluck([0, 1], [[1, 2, 3], [4, 5, 7]]))
	[(1, 2), (4, 5)]

	See Also
	--------
		get
		map
	"""
	if isinstance(ind, list):
		if not isSentinel(default, no_default):
			return _pluck_list_default(ind, seqs, default)
		if PyList_GET_SIZE(ind) < 10:
			return _pluck_list(ind, seqs)
		return map(itemgetter(*ind), seqs)
	if isSentinel(default, no_default):
		return _pluck_index(ind, seqs)
	return _pluck_index_default(ind, seqs, default)

cdef class _getter_list:
	"""I use this to get a `tuple` of one item for a `list` of one index.

	(AI generated docstring)

	`operator.itemgetter` returns the item itself when it has only one index.
	"""
	def __cinit__(self, list ind not None):
		self.ind = ind[0]

	def __call__(self, object seq):
		return (seq[self.ind],)

cdef class _getter_null:
	"""I use this to get an empty `tuple` for an empty `list`, which `operator.itemgetter` refuses.

	(AI generated docstring)
	"""
	def __call__(self, object seq):
		return ()

cpdef object getter(object index):
	"""Make a function that gets an item, or several items, by index or key.

	(AI generated docstring)

	You can use the result where a function of one argument is necessary, such as a `key` parameter.
	It selects items as `get` does, without a default for missing items.

	Parameters
	----------
	index : Key | list[Key]
		Index or key of the item. A `list` selects several items.

	Returns
	-------
	getItems : Callable[[CanGetitem[Key, Value]], Value | tuple[Value, ...]]
		Function that returns one item, or a `tuple` of items if `index` is a `list`. An empty `list`
		gives an empty `tuple`, and a `list` of one index gives a `tuple` of one item.

	See Also
	--------
	`get`
		Get the items directly.
	`pluck`
		Get the items from each item of an iterable.
	"""
	if isinstance(index, list):
		if PyList_GET_SIZE(index) == 0:
			return _getter_null()
		elif PyList_GET_SIZE(index) == 1:
			return _getter_list(index)
		return itemgetter(*index)
	return itemgetter(index)

cpdef object join(object leftkey, object leftseq,
				  object rightkey, object rightseq,
				  object left_default='__no__default__',
				  object right_default='__no__default__'):
	"""Join two sequences on common attributes

	(AI generated docstring)

	This is a semi-streaming operation. The LEFT sequence is fully evaluated and placed into memory.
	The RIGHT sequence is evaluated lazily and so can be arbitrarily large. If you supply
	`right_default`, then unique keys of `rightseq` will also be stored in memory.

	The result has one pair for each combination of a left item and a right item that share a key. An
	item without a match is not in the result, unless you supply a default for the item that is
	missing. `left_default` therefore keeps every item of `rightseq`, `right_default` keeps every item
	of `leftseq`, and both together make a full outer join.

	The pairs follow the order of `rightseq`. The unmatched items of `leftseq` come last.

	Parameters
	----------
	leftkey : Callable[[T], Hashable] | Hashable | list[Key]
		How to get the key of an item in `leftseq`. Usually, `leftkey` is a function to apply to the
		item. If it is not callable, it is an index or a key of the item, and a `list` of them makes a
		`tuple` of values the key.
	leftseq : Iterable[T]
		Left items. `join` reads all of them immediately.
	rightkey : Callable[[Value], Hashable] | Hashable | list[Key]
		How to get the key of an item in `rightseq`, in the same way as `leftkey`.
	rightseq : Iterable[Value]
		Right items.
	left_default : Default
		Value to pair with each item of `rightseq` that has no match.
	right_default : Default
		Value to pair with each item of `leftseq` that has no match.

	Returns
	-------
	pairs : Iterator[tuple[T | Default, Value | Default]]
		Pairs of a left item and a right item.

	Raises
	------
	TypeError
		A key is not hashable. The join is implemented as a hash join.

	Examples
	--------
	>>> friends = [('Alice', 'Edith'), ('Alice', 'Zhao'), ('Edith', 'Alice'), ('Zhao', 'Alice'), ('Zhao', 'Edith')]

	>>> cities = [('Alice', 'NYC'), ('Alice', 'Chicago'), ('Dan', 'Sydney'), ('Edith', 'Paris'), ('Edith', 'Berlin'), ('Zhao', 'Shanghai')]

	>>> # Vacation opportunities
	>>> # In what cities do people have friends?
	>>> result = join(second, friends, first, cities)
	>>> for (a, b), (c, d) in sorted(unique(result)):
	...     print((a, d))
	('Alice', 'Berlin')
	('Alice', 'Paris')
	('Alice', 'Shanghai')
	('Edith', 'Chicago')
	('Edith', 'NYC')
	('Zhao', 'Chicago')
	('Zhao', 'NYC')
	('Zhao', 'Berlin')
	('Zhao', 'Paris')

	Specify outer joins with keyword arguments `left_default` and/or `right_default`. Here is a full
	outer join in which unmatched elements are paired with None.

	>>> identity = lambda x: x
	>>> list(join(identity, [1, 2, 3], identity, [2, 3, 4], left_default=None, right_default=None))
	[(2, 2), (3, 3), (None, 4), (1, None)]

	If the keys are not callable, then it is assumed that indexing was intended.

	>>> # result = join(second, friends, first, cities)
	>>> result = join(1, friends, 0, cities)  # doctest: +SKIP
	"""
	cdef bint leftDefaultAbsent = isSentinel(left_default, no_default)
	cdef bint rightDefaultAbsent = isSentinel(right_default, no_default)
	if leftDefaultAbsent and rightDefaultAbsent:
		if callable(rightkey):
			return _inner_join_key(leftkey, leftseq, rightkey, rightseq,
								   left_default, right_default)
		elif isinstance(rightkey, list):
			return _inner_join_indices(leftkey, leftseq, rightkey, rightseq,
									   left_default, right_default)
		else:
			return _inner_join_index(leftkey, leftseq, rightkey, rightseq,
									 left_default, right_default)
	elif not leftDefaultAbsent and rightDefaultAbsent:
		if callable(rightkey):
			return _right_outer_join_key(leftkey, leftseq, rightkey, rightseq,
										 left_default, right_default)
		elif isinstance(rightkey, list):
			return _right_outer_join_indices(leftkey, leftseq, rightkey, rightseq,
											 left_default, right_default)
		else:
			return _right_outer_join_index(leftkey, leftseq, rightkey, rightseq,
										   left_default, right_default)
	elif leftDefaultAbsent and not rightDefaultAbsent:
		if callable(rightkey):
			return _left_outer_join_key(leftkey, leftseq, rightkey, rightseq,
										left_default, right_default)
		elif isinstance(rightkey, list):
			return _left_outer_join_indices(leftkey, leftseq, rightkey, rightseq,
											left_default, right_default)
		else:
			return _left_outer_join_index(leftkey, leftseq, rightkey, rightseq,
										  left_default, right_default)
	else:
		if callable(rightkey):
			return _outer_join_key(leftkey, leftseq, rightkey, rightseq,
								   left_default, right_default)
		elif isinstance(rightkey, list):
			return _outer_join_indices(leftkey, leftseq, rightkey, rightseq,
									   left_default, right_default)
		else:
			return _outer_join_index(leftkey, leftseq, rightkey, rightseq,
									 left_default, right_default)

cdef class _join:
	"""I use this to hold the state that every kind of `join` needs.

	(AI generated docstring)

	`d` has the left items, grouped by key, and `matches` has the left items that share the key of
	`right`, the current right item. A subclass such as `_outer_join` decides which pairs to yield.
	Each of its own subclasses implements `rightkey` for one kind of `rightkey` argument: a function
	(`_key`), an index (`_index`), or a `list` of indices (`_indices`).
	"""
	def __cinit__(self,
				  object leftkey, object leftseq,
				  object rightkey, object rightseq,
				  object left_default=no_default,
				  object right_default=no_default):
		self.left_default = left_default
		self.right_default = right_default

		self._rightkey = rightkey
		self.rightseq = iter(rightseq)
		if isinstance(rightkey, list):
			self.N = len(rightkey)

		self.d = groupby(leftkey, leftseq)
		self.seen_keys = set()
		self.matches = []
		self.right = None

		self.is_rightseq_exhausted = False

	def __iter__(self):
		return self

	cdef object rightkey(self):
		pass

cdef class _right_outer_join(_join):
	"""I use this to pair each unmatched right item with `left_default`.

	(AI generated docstring)
	"""
	def __next__(self):
		cdef PyObject *obj
		if self.i == PyList_GET_SIZE(self.matches):
			self.right = next(self.rightseq)
			key = self.rightkey()
			obj = PyDict_GetItemWithError(self.d, key)
			if obj is NULL:
				return (self.left_default, self.right)
			self.matches = <object>obj
			self.i = 0
		match = <object>PyList_GET_ITEM(self.matches, self.i)  # skip error checking
		self.i += 1
		return (match, self.right)

cdef class _right_outer_join_key(_right_outer_join):
	cdef object rightkey(self):
		return self._rightkey(self.right)

cdef class _right_outer_join_index(_right_outer_join):
	cdef object rightkey(self):
		return self.right[self._rightkey]

cdef class _right_outer_join_indices(_right_outer_join):
	cdef object rightkey(self):
		keyval = PyTuple_New(self.N)
		for i in range(self.N):
			val = <object>PyList_GET_ITEM(self._rightkey, i)
			val = self.right[val]
			Py_INCREF(val)
			PyTuple_SET_ITEM(keyval, i, val)
		return keyval

cdef class _outer_join(_join):
	"""I use this to pair each unmatched item, left or right, with a default.

	(AI generated docstring)
	"""
	def __next__(self):
		cdef PyObject *obj
		if not self.is_rightseq_exhausted:
			if self.i == PyList_GET_SIZE(self.matches):
				try:
					self.right = next(self.rightseq)
				except StopIteration:
					self.is_rightseq_exhausted = True
					self.keys = iter(self.d)
					return next(self)
				key = self.rightkey()
				PySet_Add(self.seen_keys, key)
				obj = PyDict_GetItemWithError(self.d, key)
				if obj is NULL:
					return (self.left_default, self.right)
				self.matches = <object>obj
				self.i = 0
			match = <object>PyList_GET_ITEM(self.matches, self.i)  # skip error checking
			self.i += 1
			return (match, self.right)

		else:
			if self.i == PyList_GET_SIZE(self.matches):
				key = next(self.keys)
				while key in self.seen_keys:
					key = next(self.keys)
				obj = PyDict_GetItemWithError(self.d, key)
				self.matches = <object>obj
				self.i = 0
			match = <object>PyList_GET_ITEM(self.matches, self.i)  # skip error checking
			self.i += 1
			return (match, self.right_default)

cdef class _outer_join_key(_outer_join):
	cdef object rightkey(self):
		return self._rightkey(self.right)

cdef class _outer_join_index(_outer_join):
	cdef object rightkey(self):
		return self.right[self._rightkey]

cdef class _outer_join_indices(_outer_join):
	cdef object rightkey(self):
		keyval = PyTuple_New(self.N)
		for i in range(self.N):
			val = <object>PyList_GET_ITEM(self._rightkey, i)
			val = self.right[val]
			Py_INCREF(val)
			PyTuple_SET_ITEM(keyval, i, val)
		return keyval

cdef class _left_outer_join(_join):
	"""I use this to pair each unmatched left item with `right_default`.

	(AI generated docstring)
	"""
	def __next__(self):
		cdef PyObject *obj
		if not self.is_rightseq_exhausted:
			if self.i == PyList_GET_SIZE(self.matches):
				obj = NULL
				while obj is NULL:
					try:
						self.right = next(self.rightseq)
					except StopIteration:
						self.is_rightseq_exhausted = True
						self.keys = iter(self.d)
						return next(self)
					key = self.rightkey()
					PySet_Add(self.seen_keys, key)
					obj = PyDict_GetItemWithError(self.d, key)
				self.matches = <object>obj
				self.i = 0
			match = <object>PyList_GET_ITEM(self.matches, self.i)  # skip error checking
			self.i += 1
			return (match, self.right)

		else:
			if self.i == PyList_GET_SIZE(self.matches):
				key = next(self.keys)
				while key in self.seen_keys:
					key = next(self.keys)
				obj = PyDict_GetItemWithError(self.d, key)
				self.matches = <object>obj
				self.i = 0
			match = <object>PyList_GET_ITEM(self.matches, self.i)  # skip error checking
			self.i += 1
			return (match, self.right_default)

cdef class _left_outer_join_key(_left_outer_join):
	cdef object rightkey(self):
		return self._rightkey(self.right)

cdef class _left_outer_join_index(_left_outer_join):
	cdef object rightkey(self):
		return self.right[self._rightkey]

cdef class _left_outer_join_indices(_left_outer_join):
	cdef object rightkey(self):
		keyval = PyTuple_New(self.N)
		for i in range(self.N):
			val = <object>PyList_GET_ITEM(self._rightkey, i)
			val = self.right[val]
			Py_INCREF(val)
			PyTuple_SET_ITEM(keyval, i, val)
		return keyval

cdef class _inner_join(_join):
	"""I use this to leave out each unmatched item.

	(AI generated docstring)
	"""
	def __next__(self):
		cdef PyObject *obj = NULL
		if self.i == PyList_GET_SIZE(self.matches):
			while obj is NULL:
				self.right = next(self.rightseq)
				key = self.rightkey()
				obj = PyDict_GetItemWithError(self.d, key)
			self.matches = <object>obj
			self.i = 0
		match = <object>PyList_GET_ITEM(self.matches, self.i)  # skip error checking
		self.i += 1
		return (match, self.right)

cdef class _inner_join_key(_inner_join):
	cdef object rightkey(self):
		return self._rightkey(self.right)

cdef class _inner_join_index(_inner_join):
	cdef object rightkey(self):
		return self.right[self._rightkey]

cdef class _inner_join_indices(_inner_join):
	cdef object rightkey(self):
		keyval = PyTuple_New(self.N)
		for i in range(self.N):
			val = <object>PyList_GET_ITEM(self._rightkey, i)
			val = self.right[val]
			Py_INCREF(val)
			PyTuple_SET_ITEM(keyval, i, val)
		return keyval

cdef class _diff_key:
	"""I use this to compare the items of `diff` by the results of `key`.

	(AI generated docstring)

	I apply `key` to every item of a `tuple` before I compare any of the results, so an early
	difference doesn't prevent a call to `key`.
	"""
	def __cinit__(self, object seqs, object key, object default=no_default):
		self.N = len(seqs)
		if self.N < 2:
			raise TypeError('Too few sequences given (min 2 required)')
		if isSentinel(default, no_default):
			self.iters = zip(*seqs)
		else:
			self.iters = zip_longest(*seqs, fillvalue=default)
		self.key = key

	def __iter__(self):
		return self

	def __next__(self):
		cdef object val, items, keys
		cdef Py_ssize_t i
		while True:
			items = next(self.iters)
			keys = tuple(map(self.key, items))
			val = <object>PyTuple_GET_ITEM(keys, 0)
			for i in range(1, self.N):
				if PyObject_RichCompareBool(val, <object>PyTuple_GET_ITEM(keys, i), Py_NE):
					return items

cdef class _diff_identity:
	"""I use this to compare the items of `diff` directly.

	(AI generated docstring)
	"""
	def __cinit__(self, object seqs, object default=no_default):
		self.N = len(seqs)
		if self.N < 2:
			raise TypeError('Too few sequences given (min 2 required)')
		if isSentinel(default, no_default):
			self.iters = zip(*seqs)
		else:
			self.iters = zip_longest(*seqs, fillvalue=default)

	def __iter__(self):
		return self

	def __next__(self):
		cdef object val, val2, items
		cdef Py_ssize_t i
		while True:
			items = next(self.iters)
			val = <object>PyTuple_GET_ITEM(items, 0)
			for i in range(1, self.N):
				val2 = <object>PyTuple_GET_ITEM(items, i)
				if PyObject_RichCompareBool(val, val2, Py_NE):
					return items

cdef object c_diff(object seqs, object default=no_default, object key=None):
	"""I use this to choose the iterator for `diff`, and to offer `diff` to other Cython modules.

	(AI generated docstring)
	"""
	if key is None:
		return _diff_identity(seqs, default=default)
	else:
		return _diff_key(seqs, key, default=default)

def diff(*seqs, default=no_default, key=None):
	"""Return those items that differ between sequences

	(AI generated docstring)

	You can compare two or more sequences position by position. For each position at which the items
	are not all equal, the result has a `tuple` with the item of each sequence.

	Parameters
	----------
	*seqs : Iterable[T]
		Sequences to compare. You can also supply one `list` that contains the sequences.
	default : Value
		Value that pads each shorter sequence. If you omit `default`, the comparison ends with the
		shortest sequence.
	key : Callable[[T | Value], object] | None = None
		Function whose results `diff` compares instead of the items. `diff` applies `key` to every
		item of each `tuple`, including `default`, before it compares the results. `diff` therefore
		makes every call to `key`, with its side effects and exceptions, even if the first results
		already differ.

	Returns
	-------
	differences : Iterator[tuple[T | Value, ...]]
		The items at each position where the sequences differ. The tuples have the items themselves,
		not the results of `key`.

	Raises
	------
	TypeError
		You supply fewer than two sequences.

	Examples
	--------
	>>> list(diff([1, 2, 3], [1, 2, 10, 100]))
	[(3, 10)]

	Shorter sequences may be padded with a `default` value:

	>>> list(diff([1, 2, 3], [1, 2, 10, 100], default=None))
	[(3, 10), (None, 100)]

	A `key` function changes what `diff` compares:

	>>> list(diff(['apples', 'bananas'], ['Apples', 'Oranges'], key=str.lower))
	[('bananas', 'Oranges')]
	"""
	N = len(seqs)
	if N == 1 and isinstance(seqs[0], list):
		seqs = seqs[0]
	return c_diff(seqs, default=default, key=key)

cpdef object topk(object k, object seq, object key=None):
	"""Find the k largest elements of a sequence

	(AI generated docstring)

	You can get the largest items in descending order. Items that compare equal keep their order from
	`seq`. Operates lazily in `n*log(k)` time.

	Parameters
	----------
	k : int
		Number of items to find. If `seq` has fewer items, or if `k` is larger than `sys.maxsize`, you
		get every item. If `k` is less than 1, the result is empty.
	seq : Iterable[T]
		Items to compare.
	key : Callable[[T], SupportsRichComparison] | Hashable | list[Key] | None = None
		Function whose results `topk` compares instead of the items. If `key` is not callable, it is
		an index or a key of each item, and a `list` of them compares a `tuple` of values.

	Returns
	-------
	itemsLargest : tuple[T, ...]
		The `k` largest items of `seq`, from largest to smallest.

	See Also
	--------
	`heapq.nlargest`
		Get the same items in a `list`, with the parameters in the same order.

	Examples
	--------
	>>> topk(2, [1, 100, 10, 1000])
	(1000, 100)

	Use a key function to change sorted order

	>>> topk(2, ['Alice', 'Bob', 'Charlie', 'Dan'], key=len)
	('Charlie', 'Alice')
	"""
	cdef Py_ssize_t i = max(0, min(index(k), maxsize))
	cdef object item, val, top
	cdef object it = iter(seq)
	cdef object _heapreplace = heapreplace
	cdef list pq = []

	if key is not None and not callable(key):
		key = getter(key)

	if i < 2:
		if i < 1:
			return ()
		top = list(take(1, it))
		if len(top) == 0:
			return ()
		it = concatv(top, it)
		if key is None:
			return (max(it),)
		else:
			return (max(it, key=key),)

	for item in it:
		if key is None:
			PyList_Append(pq, (item, i))
		else:
			PyList_Append(pq, (key(item), i, item))
		i -= 1
		if i == 0:
			break
	if i != 0:
		pq.sort(reverse=True)
		k = 0 if key is None else 2
		return tuple([item[k] for item in pq])

	heapify(pq)
	top = pq[0][0]
	if key is None:
		for item in it:
			if top < item:
				_heapreplace(pq, (item, i))
				top = pq[0][0]
				i -= 1
	else:
		for item in it:
			val = key(item)
			if top < val:
				_heapreplace(pq, (val, i, item))
				top = pq[0][0]
				i -= 1

	pq.sort(reverse=True)
	k = 0 if key is None else 2
	return tuple([item[k] for item in pq])

cpdef object peek(object seq):
	"""Retrieve the next element of a sequence

	Returns the first element and an iterable equivalent to the original
	sequence, still having the element retrieved.

	>>> seq = [0, 1, 2, 3, 4]
	>>> first, seq = peek(seq)
	>>> first
	0
	>>> list(seq)
	[0, 1, 2, 3, 4]
	"""
	iterator = iter(seq)
	item = next(iterator)
	return item, chain((item,), iterator)

cpdef object peekn(object n, object seq):
	"""Retrieve the next n elements of a sequence

	(AI generated docstring)

	Returns a tuple of the first n elements and an iterable equivalent to the original, still having
	the elements retrieved. If `seq` is an iterator, continue with the returned iterator, because
	`peekn` takes items from `seq`.

	Parameters
	----------
	n : int
		Number of items to retrieve. If `seq` has fewer items, you get all of them.
	seq : Iterable[T]
		Items to retrieve from.

	Returns
	-------
	peeked : tuple[T, ...]
		The first `n` items.
	seq : Iterator[T]
		Every item, including the items in `peeked`.

	Raises
	------
	ValueError
		`n` is negative.

	Warns
	-----
	UserWarning
		`n` is larger than `sys.maxsize`. The function uses `sys.maxsize` instead.

	See Also
	--------
	`peek`
		Retrieve one item, which is not in a `tuple`.

	Examples
	--------
	>>> seq = [0, 1, 2, 3, 4]
	>>> first_two, seq = peekn(2, seq)
	>>> first_two
	(0, 1)
	>>> list(seq)
	[0, 1, 2, 3, 4]
	"""
	iterator = iter(seq)
	peeked = tuple(take(n, iterator))
	return peeked, chain(iter(peeked), iterator)

cdef class random_sample:
	"""Return elements from a sequence with probability of prob

	Returns a lazy iterator of random items from seq.

	``random_sample`` considers each item independently and without
	replacement. See below how the first time it returned 13 items and the
	next time it returned 6 items.

	>>> seq = list(range(100))
	>>> list(random_sample(0.1, seq))  # doctest: +SKIP
	[6, 9, 19, 35, 45, 50, 58, 62, 68, 72, 78, 86, 95]
	>>> list(random_sample(0.1, seq))  # doctest: +SKIP
	[6, 44, 54, 61, 69, 94]

	Providing an integer seed for ``random_state`` will result in
	deterministic sampling. Given the same seed it will return the same sample
	every time.

	>>> list(random_sample(0.1, seq, random_state=2016))
	[7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]
	>>> list(random_sample(0.1, seq, random_state=2016))
	[7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]

	``random_state`` can also be any object with a method ``random`` that
	returns floats between 0.0 and 1.0 (exclusive).

	>>> from random import Random
	>>> randobj = Random(2016)
	>>> list(random_sample(0.1, seq, random_state=randobj))
	[7, 9, 19, 25, 30, 32, 34, 48, 59, 60, 81, 98]
	"""
	def __cinit__(self, object prob, object seq, random_state=None):
		self.prob = float(prob)
		self.iter_seq = iter(seq)
		if not hasattr(random_state, 'random'):
			from random import Random

			random_state = Random(random_state)
		self.random_func = random_state.random

	def __iter__(self):
		return self

	def __next__(self):
		cdef object item = next(self.iter_seq)
		while not (self.random_func() < self.prob):
			item = next(self.iter_seq)
		return item
