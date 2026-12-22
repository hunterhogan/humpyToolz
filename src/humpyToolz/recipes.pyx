# cython: embedsignature=True
# cython: freethreading_compatible=True
# cython: language_level=3
"""Count and partition the items of an iterable by a key.

(AI generated docstring)

Contents
--------
Functions
	countby
		Count the items that share a key.
	partitionby
		Divide an iterable at each change of a key.
"""
from cpython.sequence cimport PySequence_Tuple
from humpyToolz.itertoolz cimport frequencies, pluck

import itertools

# cdef alias to eliminate global lookups
cdef object groupby = itertools.groupby
del itertools

__all__ = ['countby', 'partitionby']

cpdef object countby(object key, object seq):
	"""Count elements of a collection by a key function.

	Returns
	-------
	countBy : dict[K, int]
		A dictionary mapping keys to the number of times they occur in `seq`.

	>>> countby(len, ['cat', 'mouse', 'dog'])
	{3: 2, 5: 1}

	>>> def iseven(x):
	...     return x % 2 == 0
	>>> countby(iseven, [1, 2, 3])  # doctest:+SKIP
	{True: 1, False: 2}

	See Also
	--------
		groupby
	"""
	if not callable(key):
		return frequencies(pluck(key, seq))
	return frequencies(map(key, seq))

cdef class partitionby:
	"""Partition a sequence according to a function.

	Partition `seq` into a sequence of tuples such that, when traversing `seq`, every time the output
	of `func` changes a new tuple is started and that and subsequent items are collected into that
	tuple.

	Returns
	-------
	partitionBy : Iterator[tuple[T, ...]]
		An iterator of tuples, each containing a partition of `seq`.

	Examples
	--------
	>>> is_space = lambda c: c == ' '
	>>> list(partitionby(is_space, 'I have space'))
	[('I',), (' ',), ('h', 'a', 'v', 'e'), (' ',), ('s', 'p', 'a', 'c', 'e')]

	>>> is_large = lambda x: x > 10
	>>> list(partitionby(is_large, [1, 2, 1, 99, 88, 33, 99, -1, 5]))
	[(1, 2, 1), (99, 88, 33, 99), (-1, 5)]

	See Also
	--------
		partition groupby itertools.groupby
	"""
	def __cinit__(self, object func, object seq):
		self.iter_groupby = groupby(seq, key=func)

	def __iter__(self):
		return self

	def __next__(self):
		cdef object key, val
		key, val = next(self.iter_groupby)
		return PySequence_Tuple(val)
