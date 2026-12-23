"""I use this module to create the curried functions exposed by `humpyToolz.curried`."""
from __future__ import annotations

import humpyToolz

accumulate = humpyToolz.curry(humpyToolz.accumulate)
assoc_in = humpyToolz.curry(humpyToolz.assoc_in)
associateKeyValue = humpyToolz.curry(humpyToolz.associateKeyValue)
cons = humpyToolz.curry(humpyToolz.cons)
countby = humpyToolz.curry(humpyToolz.countby)
dissociatePile = humpyToolz.curry(humpyToolz.dissociatePile)
do = humpyToolz.curry(humpyToolz.do)
drop = humpyToolz.curry(humpyToolz.drop)
excepts = humpyToolz.curry(humpyToolz.excepts)
filter = humpyToolz.curry(humpyToolz.filter)  # ruff: ignore[builtin-variable-shadowing]
filterItem = humpyToolz.curry(humpyToolz.filterItem)
filterKey = humpyToolz.curry(humpyToolz.filterKey)
filterValue = humpyToolz.curry(humpyToolz.filterValue)
get = humpyToolz.curry(humpyToolz.get)
get_in = humpyToolz.curry(humpyToolz.get_in)
groupby = humpyToolz.curry(humpyToolz.groupby)
interpose = humpyToolz.curry(humpyToolz.interpose)
isdistinct = humpyToolz.curry(humpyToolz.isdistinct)
iterate = humpyToolz.curry(humpyToolz.iterate)
join = humpyToolz.curry(humpyToolz.join)
map = humpyToolz.curry(humpyToolz.map)  # ruff: ignore[builtin-variable-shadowing]
mapcat = humpyToolz.curry(humpyToolz.mapcat)
mapItem = humpyToolz.curry(humpyToolz.mapItem)
mapKey = humpyToolz.curry(humpyToolz.mapKey)
mapValue = humpyToolz.curry(humpyToolz.mapValue)
nth = humpyToolz.curry(humpyToolz.nth)
partial = humpyToolz.curry(humpyToolz.partial)
partition = humpyToolz.curry(humpyToolz.partition)
partition_all = humpyToolz.curry(humpyToolz.partition_all)
partitionby = humpyToolz.curry(humpyToolz.partitionby)
peekn = humpyToolz.curry(humpyToolz.peekn)
pluck = humpyToolz.curry(humpyToolz.pluck)
random_sample = humpyToolz.curry(humpyToolz.random_sample)
reduce = humpyToolz.curry(humpyToolz.reduce)
reduceby = humpyToolz.curry(humpyToolz.reduceby)
remove = humpyToolz.curry(humpyToolz.remove)
sliding_window = humpyToolz.curry(humpyToolz.sliding_window)
sorted = humpyToolz.curry(humpyToolz.sorted)  # ruff: ignore[builtin-variable-shadowing]
tail = humpyToolz.curry(humpyToolz.tail)
take = humpyToolz.curry(humpyToolz.take)
take_nth = humpyToolz.curry(humpyToolz.take_nth)
topk = humpyToolz.curry(humpyToolz.topk)
unique = humpyToolz.curry(humpyToolz.unique)
update_in = humpyToolz.curry(humpyToolz.update_in)

assoc = associateKeyValue
dissoc = dissociatePile
itemfilter = filterItem
itemmap = mapItem
keyfilter = filterKey
keymap = mapKey
valfilter = filterValue
valmap = mapValue
del humpyToolz
