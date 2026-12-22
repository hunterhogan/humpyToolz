"""The generator of `humpyToolz._signatureStubs`, and whether the generated modules are current.

(AI generated docstring)

The generator is in `factory`, which only a checkout has, and it uses astToolkit, which requires Python 3.14 or later and only the
`development` dependency group installs. Without either one, pytest skips this module. To test it alone, run
`pytest tests/test_signatureStubs.py`, which fails if pytest skips the module.
"""
from __future__ import annotations

from filecmp import dircmp
from tests import assertEqualTo
from typing import TYPE_CHECKING
import ast
import importlib.resources
import pytest
import sys

if TYPE_CHECKING:
	from pathlib import Path

pytest.importorskip('astToolkit', reason='astToolkit requires Python 3.14 or later and the `development` dependency group.')
signatureStubs = pytest.importorskip('factory.signatureStubs', reason='Only a checkout has `factory`.')

@pytest.mark.skipif(sys.version_info[:2] != (3, 14), reason='Python 3.14 generates the checked-in modules; another version can name positional-only parameters differently.')
def test_writeSignatureStubs(pathPackageStubs: Path) -> None:
	signatureStubs.writeSignatureStubs()
	comparison: dircmp[str] = dircmp(str(importlib.resources.files('humpyToolz._signatureStubs')), str(pathPackageStubs / '_signatureStubs')
		, ignore=['__pycache__'], shallow=False)
	assertEqualTo((comparison.left_only, comparison.right_only, comparison.diff_files, comparison.funny_files), ([], [], [], [])
		, signatureStubs.writeSignatureStubs.__name__)

@pytest.mark.parametrize('source, expected', (
	pytest.param("""
if sys.version_info >= (3, 15):
	def frozendict(map: object, /) -> None: ...
else:
	def bin(number: int, /) -> str: ...
""", """
import sys
import typing
if sys.version_info >= (3, 15):
	def frozendict(map, /): ...
else:
	def bin(number, /): ...
""", id='branchesKept'),
	pytest.param("""
if sys.version_info >= (3, 14):
	class Placeholder: ...
	sentinel: Placeholder
else:
	def reduce(function: object, iterable: object) -> object: ...
""", """
import sys
import typing
if sys.version_info >= (3, 14):
	pass
else:
	def reduce(function, iterable): ...
""", id='branchEmptied'),
	pytest.param("""
if sys.version_info >= (3, 14):
	from types import GenericAlias
""", """
import sys
import typing
""", id='branchesWithoutSignature'),
	pytest.param("""
@overload
def getattr(o: object, name: str, default: None, /) -> object | None: ...
@overload
def getattr(o: object, name: str, default: bool, /) -> object | bool: ...
@overload
def getattr(o: object, name: str, /) -> object: ...
""", """
import sys
import typing
@typing.overload
def getattr(o, name, default, /): ...
@typing.overload
def getattr(o, name, /): ...
def getattr(*args, **kwargs): ...
""", id='overloadsIdentical'),
	pytest.param("""
@typing.overload
def iter(object: object, /) -> object: ...
@typing.overload
def iter(object: object, sentinel: object, /) -> object: ...
@typing.overload
def next(i: object, /) -> object: ...
@typing.overload
def next(i: object, default: object = 13, /) -> object: ...
def len(obj: object, /) -> int: ...
@typing.overload
def vars(object: type, /) -> object: ...
""", """
import sys
import typing
@typing.overload
def iter(object, /): ...
@typing.overload
def iter(object, sentinel, /): ...
def iter(*args, **kwargs): ...
@typing.overload
def next(i, /): ...
@typing.overload
def next(i, default=..., /): ...
def next(*args, **kwargs): ...
def len(obj, /): ...
@typing.overload
def vars(object, /): ...
def vars(*args, **kwargs): ...
""", id='overloadsImplemented'),
	pytest.param("""
if sys.version_info >= (3, 13):
	@overload
	def batched(iterable: object, n: int, *, strict: bool) -> object: ...
	@overload
	def batched(iterable: object, n: int) -> object: ...
else:
	@overload
	def batched(iterable: object, n: int) -> object: ...
""", """
import sys
import typing
if sys.version_info >= (3, 13):
	@typing.overload
	def batched(iterable, n, *, strict): ...
	@typing.overload
	def batched(iterable, n): ...
	def batched(*args, **kwargs): ...
else:
	@typing.overload
	def batched(iterable, n): ...
	def batched(*args, **kwargs): ...
""", id='overloadsImplementedInBranches'),
	pytest.param("""
@overload
def map(func: object, iterable: object, /, *, strict: bool = False) -> object: ...
@overload
def map(func: object, iterable: object, iter2: object, /, *, strict: bool = False) -> object: ...
@overload
def map(func: object, iterable: object, iter2: object, iter3: object, /, *iterables: object, strict: bool = False) -> object: ...
""", """
import sys
import typing
def map(func, iterable, /, *iterables, strict=...): ...
""", id='overloadsArities'),
	pytest.param("""
@overload
def map(func: object, /) -> object: ...
@overload
def map(func: object, iterable: object, iter2: object, /, *iterables: object) -> object: ...
""", """
import sys
import typing
@typing.overload
def map(func, /): ...
@typing.overload
def map(func, iterable, iter2, /, *iterables): ...
def map(*args, **kwargs): ...
""", id='overloadsArityOmitted'),
))
def test_makeSignatureStubs(source: str, expected: str) -> None:
	astModule: ast.Module = signatureStubs.makeSignatureStubs(ast.parse(source))
	assertEqualTo(ast.unparse(ast.fix_missing_locations(astModule)), ast.unparse(ast.parse(expected)), signatureStubs.makeSignatureStubs.__name__, source)

@pytest.mark.parametrize('source, expected', (
	pytest.param("""
class excepts:
	def __init__(self, exc, func): ...
	def __call__(self, x): ...
""", 'def excepts(exc, func): ...', id='init'),
	pytest.param("""
class zip:
	def __new__(cls, iter1, /): ...
	def __next__(self): ...
""", 'def zip(iter1, /): ...', id='new'),
	pytest.param("""
class dict:
	def __new__(cls, *args, **kwargs): ...
	def __init__(self, map, /): ...
""", 'def dict(map, /): ...', id='newAndInit'),
	pytest.param("""
class range:
	class Meta:
		def __init__(self, x): ...
	def __new__(cls, stop, /): ...
""", 'def range(stop, /): ...', id='classNested'),
	pytest.param("""
class juxt:
	@overload
	def __init__(self, *funcs): ...
	@overload
	def __init__(self, funcs, /): ...
""", """
@overload
def juxt(*funcs): ...
@overload
def juxt(funcs, /): ...
""", id='overloads'),
))
def test_makeConstructorStub(source: str, expected: str) -> None:
	astClassDef: ast.stmt = ast.parse(source).body[0]
	astModule: ast.Module = ast.Module(signatureStubs.makeConstructorStub(astClassDef), [])
	assertEqualTo(ast.unparse(ast.fix_missing_locations(astModule)), ast.unparse(ast.parse(expected)), signatureStubs.makeConstructorStub.__name__, source)

@pytest.mark.parametrize('source, expected', (
	pytest.param("""
cdef class excepts:
	def __cinit__(self, exc, func, handler=None): ...
	def __call__(self, x): ...
""", 'def excepts(exc, func, handler=...): ...', id='default'),
	pytest.param("""
cdef class random_sample:
	def __cinit__(self, object prob, list seq not None, *, random_state, object state=None): ...
""", 'def random_sample(prob, seq, *, random_state, state=...): ...', id='keywordOnly'),
	pytest.param("""
cdef class curry:
	def __cinit__(self, func, /, *args, **kwargs): ...
""", 'def curry(func, /, *args, **kwargs): ...', id='variadic'),
	pytest.param("""
cdef class _pluck_index:
	def __cinit__(self, ind): ...
def countby(key, seq): ...
""", '', id='identifiersOmitted'),
))
def test_makeSignatureStubsCython(source: str, expected: str) -> None:
	astModule: ast.Module = signatureStubs.makeSignatureStubsCython(source)
	assertEqualTo(ast.unparse(ast.fix_missing_locations(astModule)), ast.unparse(ast.parse(expected)), signatureStubs.makeSignatureStubsCython.__name__, source)

@pytest.mark.parametrize('name, source, expected', (
	pytest.param('str', """
/*[clinic input]
@classmethod
str.__new__ as unicode_new

    object as x: object = NULL
    encoding: str = NULL

Create a string.
[clinic start generated code]*/
""", 'def str(object=..., encoding=...): ...', id='str'),
	pytest.param('int', """
int.__new__ as long_new
    x: object(c_default="NULL") = 0
    /
    base as obase: object(c_default="NULL") = 10
[clinic start generated code]*/
""", 'def int(x=..., /, base=...): ...', id='int'),
))
def test_makeFunctionDefClinic(name: str, source: str, expected: str) -> None:
	assertEqualTo(ast.unparse(ast.fix_missing_locations(signatureStubs.makeFunctionDefClinic(name, source))), ast.unparse(ast.parse(expected))
		, signatureStubs.makeFunctionDefClinic.__name__, name, source)

def test_makeFunctionDefsDocumentation() -> None:
	source: str = """
.. class:: int(number=0, /)
           int(string, /, base=10)

   Return an integer object, such as::

      int(13)
"""
	expected: str = """
@typing.overload
def int(number=..., /): ...
@typing.overload
def int(string, /, base=...): ...
def int(*args, **kwargs): ...
"""
	astModule: ast.Module = ast.Module(signatureStubs.makeFunctionDefsDocumentation('int', source), [])
	assertEqualTo(ast.unparse(ast.fix_missing_locations(astModule)), ast.unparse(ast.parse(expected))
		, signatureStubs.makeFunctionDefsDocumentation.__name__, 'int', source)
