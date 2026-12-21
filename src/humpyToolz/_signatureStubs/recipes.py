from __future__ import annotations

import typing

@typing.overload
def countby(key, seq): ...

def countby(*args, **kwargs): ...

def partitionby(func, seq): ...
