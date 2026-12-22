# cython: embedsignature=True
# cython: freethreading_compatible=True
# cython: language_level=3
"""Compile Cython code against `humpyToolz`, and test for exceptions.

(AI generated docstring)

Contents
--------
Functions
	consume
		`more_itertools.consume`
	include_dirs
		Obtain the include directories for a Cython project.
	raises
		Check whether a call raises an exception.

Variables
	no_default
		Mark the absence of a default value.
"""
import os.path
import humpyToolz
from more_itertools import consume

__all__ = ['raises', 'no_default', 'include_dirs', 'consume']

no_default = '__no__default__'
"""Mark the absence of a default value in a call.

(AI generated docstring)

A function such as `get` compares its parameter `default` with `no_default`, so that you can supply
`None` as a real default. A function treats every `str` that is equal to `no_default` as an absent
value.
"""

def raises(err, lamda):
	"""Check whether calling `lamda` raises `err`.

	(AI generated docstring)

	You can use `raises` in test assertions to verify that a callable raises a specific
	exception type. `raises` invokes `lamda` inside a `try` block and returns `True` if
	`lamda` raises `err`, or `False` if `lamda` returns normally.

	Parameters
	----------
	err : type[Exception]
		The exception type to check for.
	lamda : Callable[[], None]
		A zero-argument callable to invoke.

	Returns
	-------
	didRaise : bool
		`True` if `lamda` raised `err`, `False` if `lamda` returned without raising.

	Examples
	--------
	From `tests.test_utils`:

		```python
			from humpyToolz.utils import raises

			assert raises(ZeroDivisionError, lambda: 1 / 0)
			assert not raises(ZeroDivisionError, lambda: 1)
		```
	"""
	try:
		lamda()
		return False
	except err:
		return True

def include_dirs():
	"""Return the directories containing the *.pxd files for ``humpyToolz``

	Use this to include ``humpyToolz`` in your own Cython project, which allows
	fast C bindings to be imported such as ``from humpyToolz cimport get``.

	Below is a minimal "setup.py" file using ``include_dirs``:

		from setuptools import setup
		from setuptools.extension import Extension
		from Cython.Build import cythonize

		import humpyToolz.utils

		ext_modules=[
			Extension("mymodule",
					  ["mymodule.pyx"],
					  include_dirs=humpyToolz.utils.include_dirs()
					 )
		]
		ext_modules = cythonize(ext_modules)

		setup(
		  name="mymodule",
		  ext_modules=ext_modules,
		)
	"""
	return os.path.split(humpyToolz.__path__[0])
