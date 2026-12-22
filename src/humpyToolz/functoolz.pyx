# cython: embedsignature=True
# cython: freethreading_compatible=True
# cython: language_level=3
"""Compose, curry, and cache functions, and pass values through them.

(AI generated docstring)

You can use these functions to build a new function from existing functions, or to apply several
functions to one value.

Contents
--------
Functions that make functions
	complement
		Make a predicate that gives the opposite answer.
	compose
		Combine functions that run from last to first.
	compose_left
		Combine functions that run from first to last.
	curry
		Make a function that accepts its arguments in several calls.
	excepts
		Make a function that handles exceptions.
	juxt
		Make a function that applies several functions to the same arguments.
	memoize
		Make a function that remembers its results.

Functions that call functions
	apply
		Call a function with the other arguments.
	do
		Call a function for its side effect.
	flip
		Call a function with its positional arguments in reverse order.
	pipe
		Pass a value through functions.
	thread_first
		Pass a value through functions as the first argument.
	thread_last
		Pass a value through functions as the last argument.

Other functions
	identity
		Obtain the argument unchanged.
"""
from collections.abc import Callable
from functools import partial
from inspect import Signature
from humpyToolz.utils import no_default
import humpyToolz._signatures as _sigs

from humpyToolz._signatures import (is_arity,
							 num_required_args, has_varargs, has_keywords,
							 is_valid_args, is_partial_args)

cimport cython
from cpython.dict cimport PyDict_Merge, PyDict_New
from cpython.object cimport (PyCallable_Check, PyObject_Call, PyObject_CallObject,
							 PyObject_RichCompare, Py_EQ, Py_NE)
from cpython.ref cimport PyObject
from cpython.sequence cimport PySequence_Concat
from cpython.set cimport PyFrozenSet_New
from cpython.tuple cimport PyTuple_Check, PyTuple_GET_SIZE

import importlib
import inspect
import operator
import sys
import types

# cdef constants to eliminate global lookups
cdef object import_module = importlib.import_module
del importlib

cdef object signature = inspect.signature
del inspect

cdef object attrgetter = operator.attrgetter
del operator

cdef object MethodType = types.MethodType
del types

cdef bint PY314 = sys.version_info >= (3, 14)
del sys

cdef object annotationlib = None
if PY314:
	annotationlib = import_module('annotationlib')

cdef object _is_arity = is_arity
cdef object _has_varargs = has_varargs
cdef object _has_keywords = has_keywords
cdef object _is_valid_args = is_valid_args
cdef object _is_partial_args = is_partial_args
cdef object _no_default = no_default
cdef object _signature_or_spec = _sigs.signature_or_spec

__all__ = ['identity', 'thread_first', 'thread_last', 'memoize', 'compose', 'compose_left',
		   'pipe', 'complement', 'juxt', 'do', 'curry', 'memoize', 'flip',
		   'excepts', 'apply']

cpdef object identity(object x):
	"""Identity function. Return x

	>>> identity(3)
	3
	"""
	return x

def apply(*func_and_args, **kwargs):
	"""Applies a function and returns the results

	>>> def double(x):
	...     return 2 * x
	>>> def inc(x):
	...     return x + 1
	>>> apply(double, 5)
	10

	>>> tuple(map(apply, [double, inc, double], [10, 500, 8000]))
	(20, 501, 16000)
	"""
	if not func_and_args:
		raise TypeError('func argument is required')
	return func_and_args[0](*func_and_args[1:], **kwargs)

cdef object c_thread_first(object val, object forms):
	cdef object form, func
	cdef tuple args
	for form in forms:
		if PyTuple_Check(form) and not PyCallable_Check(form):
			func, args = form[0], (val,) + form[1:]
			val = PyObject_CallObject(func, args)
		else:
			val = form(val)
	return val

def thread_first(val, *forms):
	"""Thread value through a sequence of functions/forms

	(AI generated docstring)

	You can write a sequence of calls in the order in which they run. Each form gets the result of the
	previous form as its first argument.

	So in general
		thread_first(x, f, (g, y, z))
	expands to
		g(f(x), y, z)

	Parameters
	----------
	val : T
		Value for the first form. Without any forms, `val` is the result.
	*forms : Callable[[T], R] | tuple[Callable[..., R], *tuple[Any, ...]]
		Functions to call. If the function expects more than one input you can specify those inputs in
		a tuple, after the function. The value is used as the first input. A form that is callable is
		always called with only the value, even if it is also a `tuple`.

	Returns
	-------
	result : R
		Result of the last form.

	Raises
	------
	TypeError
		A form is neither callable nor a `tuple`, or the first item of a `tuple` is not callable.

	See Also
	--------
	`thread_last`
		Use the value as the last input.
	`pipe`
		Pass a value through functions that take one argument.

	Examples
	--------
	>>> def double(x):
	...     return 2 * x
	>>> def inc(x):
	...     return x + 1
	>>> thread_first(1, inc, double)
	4

	>>> def add(x, y):
	...     return x + y
	>>> def pow(x, y):
	...     return x**y
	>>> thread_first(1, (add, 4), (pow, 2))  # pow(add(1, 4), 2)
	25
	"""
	return c_thread_first(val, forms)

cdef object c_thread_last(object val, object forms):
	cdef object form, func
	cdef tuple args
	for form in forms:
		if PyTuple_Check(form) and not PyCallable_Check(form):
			func, args = form[0], form[1:] + (val,)
			val = PyObject_CallObject(func, args)
		else:
			val = form(val)
	return val

def thread_last(val, *forms):
	"""Thread value through a sequence of functions/forms

	(AI generated docstring)

	You can write a sequence of calls in the order in which they run. Each form gets the result of the
	previous form as its last argument, where functions such as `map` and `filter` take their data.

	So in general
		thread_last(x, f, (g, y, z))
	expands to
		g(y, z, f(x))

	Parameters
	----------
	val : T
		Value for the first form. Without any forms, `val` is the result.
	*forms : Callable[[T], R] | tuple[Callable[..., R], *tuple[Any, ...]]
		Functions to call. If the function expects more than one input you can specify those inputs in
		a tuple, after the function. The value is used as the last input. A form that is callable is
		always called with only the value, even if it is also a `tuple`.

	Returns
	-------
	result : R
		Result of the last form.

	Raises
	------
	TypeError
		A form is neither callable nor a `tuple`, or the first item of a `tuple` is not callable.

	See Also
	--------
	`thread_first`
		Use the value as the first input.
	`pipe`
		Pass a value through functions that take one argument.

	Examples
	--------
	>>> def double(x):
	...     return 2 * x
	>>> def inc(x):
	...     return x + 1
	>>> thread_last(1, inc, double)
	4

	>>> def add(x, y):
	...     return x + y
	>>> def pow(x, y):
	...     return x**y
	>>> thread_last(1, (add, 4), (pow, 2))  # pow(2, add(4, 1))
	32

	>>> def iseven(x):
	...     return x % 2 == 0
	>>> list(thread_last([1, 2, 3], (map, inc), (filter, iseven)))
	[2, 4]
	"""
	return c_thread_last(val, forms)

cdef struct partialobject:
	PyObject _
	PyObject *fn
	PyObject *args
	PyObject *kw
	PyObject *dict
	PyObject *weakreflist

cdef object _empty_partial = partial(lambda: None)

cdef object _empty_kwargs():
	"""I use this to get what an empty `functools.partial` stores for its keyword arguments.

	(AI generated docstring)
	"""
	if <object> (<partialobject*> _empty_partial).kw is None:
		return None
	return PyDict_New()

cdef class curry:
	"""Curry a callable function

	(AI generated docstring)

	Enables partial application of arguments through calling a function with an incomplete set of
	arguments. Each incomplete call returns a new `curry` that remembers the arguments so far, and the
	call that completes the arguments returns the result of the function.

	`curry` always calls the function first. If the function raises `TypeError`, `curry` compares the
	arguments with the signature of the function, and it returns a new `curry` only if more arguments
	could make the call valid. Otherwise, you get the `TypeError`. If the function accepts `*args`, or
	if its signature is unknown, `curry` can't know whether the call was complete. When such a
	function raises `TypeError` for arguments that its signature allows, you get a new `curry`, even
	if the error came from the body of the function. Use `call` to see that `TypeError`.

	The documentation of toolz explains currying with more examples [1].

	Parameters
	----------
	func : Callable[P, T]
		Function to curry. If `func` is a `curry` or a `functools.partial`, the new `curry` has the
		same function and its stored arguments.
	*args : object
		Positional arguments to store.
	**kwargs : object
		Keyword arguments to store. A later call can replace a stored keyword argument.

	Raises
	------
	TypeError
		`func` is not callable.

	Attributes
	----------
	func : Callable[P, T]
		Function that `curry` calls.
	args : tuple[object, ...]
		Positional arguments stored so far.
	keywords : dict[str, object]
		Keyword arguments stored so far.

	See Also
	--------
	`humpyToolz.curried`
		Import functions that are already curried.

	Examples
	--------
	>>> def mul(x, y):
	...     return x * y
	>>> mul = curry(mul)

	>>> double = mul(2)
	>>> double(10)
	20

	Also supports keyword arguments

	>>> @curry  # Can use curry as a decorator
	... def f(x, y, a=10):
	...     return a * (x + y)

	>>> add = f(a=1)
	>>> add(2, 3)
	5

	References
	----------
	[1] toolz documentation, "Curry"
		https://toolz.readthedocs.io/en/latest/curry.html
	"""

	def __cinit__(self, func, /, *args, **kwargs):
		if not PyCallable_Check(func):
			raise TypeError("Input must be callable")

		# curry- or functools.partial-like object?  Unpack and merge arguments
		if (hasattr(func, 'func')
				and hasattr(func, 'args')
				and hasattr(func, 'keywords')
				and isinstance(func.args, tuple)):
			if func.keywords:
				PyDict_Merge(kwargs, func.keywords, False)
				## Equivalent to:
				# for key, val in func.keywords.items():
				#     if key not in kwargs:
				#         kwargs[key] = val
			args = func.args + args
			func = func.func

		self.func = func
		self.args = args
		self.keywords = kwargs if kwargs else _empty_kwargs()
		self.__doc__ = getattr(func, '__doc__', None)
		self.__name__ = getattr(func, '__name__', '<curry>')
		self._module = getattr(func, '__module__', None)
		self._qualname = getattr(func, '__qualname__', None)
		self._sigspec = None
		self._has_unknown_args = None

	@property
	def __module__(self):
		return self._module

	@__module__.setter
	def __module__(self, val):
		self._module = val

	@property
	def __qualname__(self):
		return self._qualname

	@__qualname__.setter
	def __qualname__(self, val):
		self._qualname = val

	def __str__(self):
		return str(self.func)

	def __repr__(self):
		return repr(self.func)

	def __hash__(self):
		return hash((self.func, self.args,
					 frozenset(self.keywords.items()) if self.keywords
					 else None))

	def __richcmp__(self, other, int op):
		is_equal = (isinstance(other, curry) and self.func == other.func and
				self.args == other.args and self.keywords == other.keywords)
		if op == Py_EQ:
			return is_equal
		if op == Py_NE:
			return not is_equal
		return PyObject_RichCompare(id(self), id(other), op)

	def __call__(self, *args, **kwargs):
		cdef object val

		if PyTuple_GET_SIZE(args) == 0:
			args = self.args
		elif PyTuple_GET_SIZE(self.args) != 0:
			args = PySequence_Concat(self.args, args)
		if self.keywords is not None:
			PyDict_Merge(kwargs, self.keywords, False)
		try:
			return self.func(*args, **kwargs)
		except TypeError as val:
			if self._should_curry_internal(args, kwargs, val):
				return type(self)(self.func, *args, **kwargs)
			raise

	def _should_curry(self, args, kwargs, exc=None):
		"""I use this to make the decision of `_should_curry_internal` for a call that did not happen.

		(AI generated docstring)

		I merge the stored arguments with `args` and `kwargs` first.
		"""
		if PyTuple_GET_SIZE(args) == 0:
			args = self.args
		elif PyTuple_GET_SIZE(self.args) != 0:
			args = PySequence_Concat(self.args, args)
		if self.keywords is not None:
			PyDict_Merge(kwargs, self.keywords, False)
		return self._should_curry_internal(args, kwargs)

	def _should_curry_internal(self, args, kwargs, exc=None):
		"""I use this to decide after a `TypeError` whether more arguments could make a valid call.

		(AI generated docstring)

		Parameters
		----------
		args : tuple[object, ...]
			Positional arguments of the failed call, including the stored arguments.
		kwargs : dict[str, object]
			Keyword arguments of the failed call, including the stored arguments.

		Returns
		-------
		shouldCurry : bool
			`True` to return a new `curry`, and `False` to raise the `TypeError` again.
		"""
		func = self.func

		# `toolz` has these three lines
		#args = self.args + args
		#if self.keywords:
		#    kwargs = dict(self.keywords, **kwargs)

		if self._has_unknown_args is None:
			sigspec = self._sigspec = _signature_or_spec(func)
			self._has_unknown_args = _has_varargs(func, sigspec) is not False
		else:
			sigspec = self._sigspec

		if _is_partial_args(func, args, kwargs, sigspec) is False:
			# Nothing can make the call valid
			return False
		elif self._has_unknown_args:
			# The call may be valid and raised a TypeError, but we curry
			# anyway because the function may have `*args`.  This is useful
			# for decorators with signature `func(*args, **kwargs)`.
			return True
		elif not _is_valid_args(func, args, kwargs, sigspec):
			# Adding more arguments may make the call valid
			return True
		else:
			# There was a genuine TypeError
			return False

	def bind(self, *args, **kwargs):
		"""Store more arguments without calling the function, even if the arguments are complete.

		(AI generated docstring)
		"""
		return type(self)(self, *args, **kwargs)

	def call(self, *args, **kwargs):
		"""Call the function with the stored arguments and these arguments.

		(AI generated docstring)

		You can use `call` to see each `TypeError` that the function raises, because `call` never
		returns a new `curry`.
		"""
		cdef object val

		if PyTuple_GET_SIZE(args) == 0:
			args = self.args
		elif PyTuple_GET_SIZE(self.args) != 0:
			args = PySequence_Concat(self.args, args)
		if self.keywords is not None:
			PyDict_Merge(kwargs, self.keywords, False)
		return self.func(*args, **kwargs)

	def __get__(self, instance, owner):
		if instance is None:
			return self
		return type(self)(self, instance)

	@property
	def __signature__(self):
		sig = signature(self.func)
		args = self.args or ()
		keywords = self.keywords or {}
		if _is_partial_args(self.func, args, keywords, sig) is False:
			raise TypeError('curry object has incorrect arguments')

		params = list(sig.parameters.values())
		skip = 0
		for param in params[:len(args)]:
			if param.kind == param.VAR_POSITIONAL:
				break
			skip += 1

		kwonly = False
		newparams = []
		for param in params[skip:]:
			kind = param.kind
			default = param.default
			if kind == param.VAR_KEYWORD:
				pass
			elif kind == param.VAR_POSITIONAL:
				if kwonly:
					continue
			elif param.name in keywords:
				default = keywords[param.name]
				kind = param.KEYWORD_ONLY
				kwonly = True
			else:
				if kwonly:
					kind = param.KEYWORD_ONLY
				if default is param.empty:
					default = _no_default
			newparams.append(param.replace(default=default, kind=kind))

		return sig.replace(parameters=newparams)

	def __reduce__(self):
		func = self.func
		modname = getattr(func, '__module__', None)
		qualname = getattr(func, '__qualname__', None)
		if qualname is None:
			qualname = getattr(func, '__name__', None)
		is_decorated = None
		if modname and qualname:
			attrs = []
			obj = import_module(modname)
			for attr in qualname.split('.'):
				if isinstance(obj, curry):
					attrs.append('func')
					obj = obj.func
				obj = getattr(obj, attr, None)
				if obj is None:
					break
				attrs.append(attr)
			if isinstance(obj, curry) and obj.func is func:
				is_decorated = obj is self
				qualname = '.'.join(attrs)
				func = '%s:%s' % (modname, qualname)

		state = (type(self), func, self.args, self.keywords, is_decorated)
		return (_restore_curry, state)

cpdef object _restore_curry(cls, func, args, kwargs, is_decorated):
	"""I use this to rebuild a `curry` that `pickle` or `copy` stored.

	(AI generated docstring)

	When `curry` decorates a function, the name of the function refers to the `curry`, so `pickle`
	cannot find the function itself. `curry.__reduce__` then stores the module and the qualified name,
	and I find the function through the decorated name.

	Parameters
	----------
	cls : type[curry[P, T]]
		Class to construct.
	func : str | Callable[P, T]
		The function, or a `str` of its module and qualified name, separated by a colon.
	args : tuple[Any, ...]
		Positional arguments to store.
	kwargs : Mapping[str, Any] | None
		Keyword arguments to store.
	is_decorated : bool | None
		`True` if the name refers to the stored `curry` itself, which is then the result.

	Returns
	-------
	curried : curry[P, T]
		The `curry` that the name refers to, or a new one with the stored arguments.
	"""
	if isinstance(func, str):
		modname, qualname = func.rsplit(':', 1)
		obj = import_module(modname)
		for attr in qualname.split('.'):
			obj = getattr(obj, attr)
		if is_decorated:
			return obj
		func = obj.func
	obj = cls(func, *args, **(kwargs or {}))
	return obj

cpdef object memoize(object func, object cache=None, object key=None):
	"""Cache a function's result for speedy future evaluation

	(AI generated docstring)

	You can avoid repeating a slow calculation. The first call with some arguments stores the result,
	and each later call with the same arguments returns the stored result.

	Considerations:
		Trades memory for speed. Only use on pure functions.

	Parameters
	----------
	func : Callable[P, T]
		Function whose results to store. An exception is not stored, so the next call with the same
		arguments calls `func` again.
	cache : MutableMapping[Key, T]
		Mapping that stores each result by its key. You can supply a mapping that already has results.
		If you omit `cache`, `memoize` uses a new, empty `dict`.
	key : Callable[[tuple[Any, ...], dict[str, Any]], Key]
		Function that calculates the key of a call. It receives an `args` tuple and `kwargs` dict as
		input, and must return a hashable value. However, the default key function should be
		sufficient most of the time.

	Returns
	-------
	funcMemoized : Callable[P, T]
		Function that takes the same arguments as `func`.

	Raises
	------
	TypeError
		The memoized function raises `TypeError` if the key of a call is not hashable.

	Keys of the cache
	-----------------
	To supply a `cache` that already has results, or to read the `cache`, you must know its keys.
	Without a `key` function, the parameters of `func` decide the form of each key.

	- If `func` has one required parameter and no other parameters, the key is the argument itself. -
	If `func` has several required parameters, or `*args`, the key is the `tuple` of the arguments.
	- If `func` also has a parameter with a default, a keyword-only parameter, or `**kwargs`, or if
		its signature is unknown, the key is a `tuple` of two items: the `tuple` of positional
		arguments, and a `frozenset` of the keyword arguments and their values. An empty item is
		`None`.

	In the first two cases, a call that uses keyword arguments has a different form of key, which
	can't equal the key of a call without them. Two calls that pass the same argument in different
	ways, such as `f(1)` and `f(x=1)`, always have different keys, so `memoize` calls `func` for each
	of them.

	Examples
	--------
	>>> def add(x, y):
	...     return x + y
	>>> add = memoize(add)

	Or use as a decorator

	>>> @memoize
	... def add(x, y):
	...     return x + y

	Use the `cache` keyword to provide a dict-like object as an initial cache

	>>> @memoize(cache={(1, 2): 3})
	... def add(x, y):
	...     return x + y

	Note that the above works as a decorator because `memoize` is curried.

	>>> # Use key function that ignores extraneous keyword arguments
	>>> @memoize(key=lambda args, kwargs: args)
	... def add(x, y, verbose=False):
	...     if verbose:
	...         print('Calculating %s + %s' % (x, y))
	...     return x + y
	"""
	return _memoize(func, cache, key)

cdef class _memoize:

	@property
	def __doc__(self):
		return self.func.__doc__

	@property
	def __name__(self):
		return self.func.__name__

	@property
	def __wrapped__(self):
		return self.func

	def __cinit__(self, func, cache, key):
		self.func = func
		if cache is None:
			self.cache = PyDict_New()
		else:
			self.cache = cache
		self.key = key

		try:
			self.may_have_kwargs = _has_keywords(func) is not False
			# Is unary function (single arg, no variadic argument or keywords)?
			self.is_unary = _is_arity(1, func)
		except TypeError:
			self.is_unary = False
			self.may_have_kwargs = True

	def __call__(self, *args, **kwargs):
		cdef object key
		if self.key is not None:
			key = self.key(args, kwargs)
		elif self.may_have_kwargs:
			key = (args or None,
				   PyFrozenSet_New(kwargs.items()) if kwargs else None)
		elif kwargs:
			key = (_memoize, args, PyFrozenSet_New(kwargs.items()))
		elif not self.is_unary:
			key = args
		elif len(args) == 1:
			key = args[0]
		else:
			return PyObject_Call(self.func, args, kwargs)

		if key in self.cache:
			return self.cache[key]
		else:
			result = PyObject_Call(self.func, args, kwargs)
			self.cache[key] = result
			return result

	def __get__(self, instance, owner):
		if instance is None:
			return self
		return curry(self, instance)

class _InstanceAnnotations(dict):
	"""I use this so that `__annotations__` of a `Compose` has the annotations of its callables.

	(AI generated docstring)

	Python also reads `__annotations__` of the class `Compose`, where the value must be a `dict`. This
	class is therefore a `dict`, which is empty for the class, and a descriptor, which calls `fget`
	for an instance.
	"""
	__slots__ = ('fget',)

	def __init__(self, fget: Callable[["Compose"], dict[str, object]]) -> None:
		self.fget = fget

	def __get__(self, obj: "Compose | None", type: type | None = None) -> dict[str, object]:
		if obj is None:
			return self
		return self.fget(obj)

class _InstanceAnnotate(property):
	"""I use this so that only an instance of `Compose` has a value for `__annotate__`.

	(AI generated docstring)

	For the class `Compose` itself, `__annotate__` is `None`.
	"""
	def __get__(self, obj: "Compose | None", type: type | None = None) -> Callable[[int], dict[str, object]] | None:
		if obj is None:
			return None
		return property.__get__(self, obj, type)

cdef class Compose:
	"""A composition of functions

	(AI generated docstring)

	You can call a `Compose` as you would call its last function. The last function receives the
	arguments, and each other function receives the result of the function after it, so that
	`Compose(f, g, h)(x, y)` is the same as `f(g(h(x, y)))`. Usually, `compose` or `compose_left`
	creates the `Compose`.

	A `Compose` describes itself as one function. Its signature and its annotations have the
	parameters of `first` and the return type of the function that runs last. Its name joins the names
	of the functions with `_of_`, as in `str_of_int`. Two `Compose` objects are equal if they have
	equal functions in the same order.

	Parameters
	----------
	*funcs : Callable[..., Any]
		Functions to combine. Without any functions, the `Compose` returns its argument, as `identity`
		does.

	Attributes
	----------
	first : Callable[..., Any]
		Function that runs first, which is the last item of `*funcs`.
	funcs : tuple[Callable[..., Any], ...]
		The other functions, in the order in which they run.

	See Also
	--------
	`compose`
		Combine functions in the same order, without a `Compose` for fewer than two functions.
	`compose_left`
		Combine functions in the opposite order.
	"""
	# fix for #103, note: we cannot use __name__ at module-scope in cython
	__module__ = 'humpyToolz.functoolz'

	def __cinit__(self, *funcs):
		if funcs:
			self.first = funcs[-1]
		else:
			self.first = identity
		self.funcs = tuple(reversed(funcs[:-1]))

	def __call__(self, *args, **kwargs):
		cdef object func, ret
		ret = PyObject_Call(self.first, args, kwargs)
		for func in self.funcs:
			ret = func(ret)
		return ret

	def __reduce__(self):
		return (Compose, (self.first,), self.funcs)

	def __setstate__(self, state):
		self.funcs = state

	def __repr__(self):
		return '{.__class__.__name__}{!r}'.format(
			self, tuple(reversed((self.first, ) + self.funcs)))

	def __eq__(self, other):
		if isinstance(other, Compose):
			return other.first == self.first and other.funcs == self.funcs
		return NotImplemented

	def __ne__(self, other):
		if isinstance(other, Compose):
			return other.first != self.first or other.funcs != self.funcs
		return NotImplemented

	def __hash__(self):
		return hash(self.first) ^ hash(self.funcs)

	def __get__(self, obj, objtype):
		if obj is None:
			return self
		else:
			return MethodType(self, obj)

	@property
	def __wrapped__(self):
		return self.first

	@property
	def __signature__(self):
		base = signature(self.first)
		if not self.funcs:
			return base
		last = signature(self.funcs[-1])
		return base.replace(return_annotation=last.return_annotation)

	@property
	def __name__(self):
		try:
			return '_of_'.join(
				f.__name__ for f in reversed((self.first,) + self.funcs)
			)
		except AttributeError:
			return type(self).__name__

	@property
	def __doc__(self):
		def composed_doc(*fs):
			"""Generate a docstring for the composition of fs.
			"""
			if not fs:
				# Argument name for the docstring.
				return '*args, **kwargs'

			return '{f}({g})'.format(f=fs[0].__name__, g=composed_doc(*fs[1:]))

		try:
			return (
				'lambda *args, **kwargs: ' +
				composed_doc(*reversed((self.first,) + self.funcs))
			)
		except AttributeError:
			# One of our callables does not have a `__name__`, whatever.
			return 'A composition of functions'

	def _combined_annotations(self, annotation_format: int | None = None) -> dict[str, object]:
		"""I use this to combine the annotations of the first and the last function that run.

		(AI generated docstring)

		Parameters
		----------
		annotation_format : int | None = None
			Format from `annotationlib.Format` for the annotations. Python before 3.14 has no formats,
			so it needs `None`.

		Returns
		-------
		annotations : dict[str, object]
			Annotation of each annotated parameter, and `return` if the last function has a return
			type. A function without a readable signature contributes nothing.
		"""
		kwargs: dict[str, int] = {}
		lazy: bool = False
		if annotation_format is not None:
			kwargs = {'annotation_format': annotation_format}
			lazy = annotation_format != annotationlib.Format.VALUE

		def annotations_of(func: object) -> dict[str, object]:
			if isinstance(func, Compose):
				return func._combined_annotations(annotation_format)
			#=SIN= upstream handling: #240 omits unavailable signatures and preserves eager annotation errors.
			try:
				sig: Signature = signature(func, **kwargs)
			except (TypeError, ValueError):
				return {}
			except NameError:
				if not lazy:
					raise
				return {}
			#=SIN= upstream comprehension: #240 filters unannotated signature parameters.
			rv: dict[str, object] = {name: param.annotation
									for name, param in sig.parameters.items()
									if param.annotation is not param.empty}
			if sig.return_annotation is not sig.empty:
				rv['return'] = sig.return_annotation
			return rv

		annotations: dict[str, object] = annotations_of(self.first)
		annotations.pop('return', None)
		last = self.first
		if self.funcs:
			last = self.funcs[-1]
		last_annotations: dict[str, object] = annotations_of(last)
		if 'return' in last_annotations:
			annotations['return'] = last_annotations['return']
		return annotations

	__annotations__ = _InstanceAnnotations(_combined_annotations)

	def _get_annotate(self) -> Callable[[int], dict[str, object]]:
		"""I use this to make the function that Python 3.14 calls to evaluate the annotations.

		(AI generated docstring)
		"""
		if not PY314:
			#=SIN= upstream protocol: #240 leaves __annotate__ absent before Python 3.14.
			raise AttributeError('__annotate__')

		def annotate(format: int) -> dict[str, object]:
			Format = annotationlib.Format
			if format == Format.STRING:
				return annotationlib.annotations_to_string(self._combined_annotations(format))
			if format in (Format.VALUE, Format.FORWARDREF):
				return self._combined_annotations(format)
			#=SIN= upstream protocol: Python annotation hooks reject unsupported formats with NotImplementedError.
			raise NotImplementedError(format)
		return annotate

	__annotate__ = _InstanceAnnotate(_get_annotate)

cdef object c_compose(object funcs):
	if not funcs:
		return identity
	elif len(funcs) == 1:
		return funcs[0]
	else:
		return Compose(*funcs)

def compose(*funcs):
	"""Compose functions to operate in series.

	Returns a function that applies other functions in sequence.

	Functions are applied from right to left so that
	``compose(f, g, h)(x, y)`` is the same as ``f(g(h(x, y)))``.

	If no arguments are provided, the identity function (f(x) = x) is returned.

	>>> inc = lambda i: i + 1
	>>> compose(str, inc)(3)
	'4'

	See Also
	--------
		compose_left
		pipe
	"""
	return c_compose(funcs)

cdef object c_compose_left(object funcs):
	if not funcs:
		return identity
	elif len(funcs) == 1:
		return funcs[0]
	else:
		return Compose(*reversed(funcs))

def compose_left(*funcs):
	"""Compose functions to operate in series.

	Returns a function that applies other functions in sequence.

	Functions are applied from left to right so that
	``compose_left(f, g, h)(x, y)`` is the same as ``h(g(f(x, y)))``.

	If no arguments are provided, the identity function (f(x) = x) is returned.

	>>> inc = lambda i: i + 1
	>>> compose_left(inc, str)(3)
	'4'

	See Also
	--------
		compose
		pipe
	"""
	return c_compose_left(funcs)

cdef object c_pipe(object data, object funcs):
	cdef object func
	for func in funcs:
		data = func(data)
	return data

def pipe(data, *funcs):
	"""Pipe a value through a sequence of functions

	I.e. ``pipe(data, f, g, h)`` is equivalent to ``h(g(f(data)))``

	We think of the value as progressing through a pipe of several
	transformations, much like pipes in UNIX

	``$ cat data | f | g | h``

	>>> double = lambda i: 2 * i
	>>> pipe(3, double, str)
	'6'

	See Also
	--------
		compose
		compose_left
		thread_first
		thread_last
	"""
	return c_pipe(data, funcs)

cdef class complement:
	"""Convert a predicate function to its logical complement.

	In other words, return a function that, for inputs that normally
	yield True, yields False, and vice-versa.

	>>> def iseven(n):
	...     return n % 2 == 0
	>>> isodd = complement(iseven)
	>>> iseven(2)
	True
	>>> isodd(2)
	False
	"""
	def __cinit__(self, func):
		self.func = func

	def __call__(self, *args, **kwargs):
		return not PyObject_Call(self.func, args, kwargs)  # use PyObject_Not?

	def __reduce__(self):
		return (complement, (self.func,))

cdef class juxt:
	"""Creates a function that calls several functions with the same arguments

	Takes several functions and returns a function that applies its arguments
	to each of those functions then returns a tuple of the results.

	Name comes from juxtaposition: the fact of two things being seen or placed
	close together with contrasting effect.

	>>> inc = lambda x: x + 1
	>>> double = lambda x: x * 2
	>>> juxt(inc, double)(10)
	(11, 20)
	>>> juxt([inc, double])(10)
	(11, 20)
	"""
	def __cinit__(self, *funcs):
		if len(funcs) == 1 and not PyCallable_Check(funcs[0]):
			funcs = funcs[0]
		self.funcs = tuple(funcs)

	def __call__(self, *args, **kwargs):
		if kwargs:
			return tuple(PyObject_Call(func, args, kwargs) for func in self.funcs)
		else:
			return tuple(PyObject_CallObject(func, args) for func in self.funcs)

	def __reduce__(self):
		return (juxt, (self.funcs,))

cpdef object do(object func, object x):
	"""Runs ``func`` on ``x``, returns ``x``

	Because the results of ``func`` are not returned, only the side
	effects of ``func`` are relevant.

	Logging functions can be made by composing ``do`` with a storage function
	like ``list.append`` or ``file.write``

	>>> from humpyToolz import compose
	>>> from humpyToolz.curried import do

	>>> log = []
	>>> inc = lambda x: x + 1
	>>> inc = compose(inc, do(log.append))
	>>> inc(1)
	2
	>>> inc(11)
	12
	>>> log
	[1, 11]
	"""
	func(x)
	return x

cdef object c_flip(object func, tuple args, dict kwargs):
	return PyObject_Call(func, args[::-1], kwargs)

def flip(func, a, b, *args, **kwargs):
	"""Call the function call with the arguments flipped

	This function is curried.
	All positional arguments are reversed, including additional arguments after
	`a` and `b`. Keyword arguments are forwarded unchanged. A call with fewer
	than two arguments for `func` returns a curried function.

	>>> def div(a, b):
	...     return a // b
	>>> flip(div, 2, 6)
	3
	>>> div_by_two = flip(div, 2)
	>>> div_by_two(4)
	2

	This is particularly useful for built in functions and functions defined
	in C extensions that accept positional only arguments. For example:
	isinstance, issubclass.

	>>> data = [1, 'a', 'b', 2, 1.5, object(), 3]
	>>> only_ints = list(filter(flip(isinstance, int), data))
	>>> only_ints
	[1, 2, 3]
	"""
	return c_flip(func, (a, b, *args), kwargs)

_flip = flip  # uncurried

cpdef object return_none(object exc):
	"""Returns None."""
	return None

cdef class excepts:
	"""A wrapper around a function to catch exceptions and
	dispatch to a handler.

	This is like a functional try/except block, in the same way that
	ifexprs are functional if/else blocks.

	Examples
	--------
	>>> excepting = excepts(ValueError, lambda a: [1, 2].index(a), lambda _: -1)
	>>> excepting(1)
	0
	>>> excepting(3)
	-1

	Multiple exceptions and default except clause.

	>>> excepting = excepts((IndexError, KeyError), lambda a: a[0])
	>>> excepting([])
	>>> excepting([1])
	1
	>>> excepting({})
	>>> excepting({0: 1})
	1
	"""

	def __cinit__(self, exc, func, handler=return_none):
		self.exc = exc
		self.func = func
		self.handler = handler

	def __call__(self, *args, **kwargs):
		try:
			return self.func(*args, **kwargs)
		except self.exc as e:
			return self.handler(e)

	@property
	def __name__(self):
		exc = self.exc
		try:
			if isinstance(exc, tuple):
				exc_name = '_or_'.join(map(attrgetter('__name__'), exc))
			else:
				exc_name = exc.__name__
			return '%s_excepting_%s' % (self.func.__name__, exc_name)
		except AttributeError:
			return 'excepting'

	@property
	def __doc__(self):
		from textwrap import dedent

		exc = self.exc
		try:
			if isinstance(exc, tuple):
				exc_name = '(%s)' % ', '.join(
					map(attrgetter('__name__'), exc),
				)
			else:
				exc_name = exc.__name__

			return dedent(
				"""\
				A wrapper around {inst.func.__name__!r} that will except:
				{exc}
				and handle any exceptions with {inst.handler.__name__!r}.

				Docs for {inst.func.__name__!r}:
				{inst.func.__doc__}

				Docs for {inst.handler.__name__!r}:
				{inst.handler.__doc__}
				"""
			).format(
				inst=self,
				exc=exc_name,
			)
		except AttributeError:
			return type(self).__doc__
