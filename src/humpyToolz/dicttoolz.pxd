from cpython.ref cimport PyObject

#======== Cython Mapping Iteration ========

cdef class _iter_mapping:
	cdef object it
	cdef object cur

ctypedef int (*f_map_next)(object p, Py_ssize_t *ppos, PyObject* *pkey, PyObject* *pval) except -1

cdef f_map_next get_map_iter(object d, PyObject* *ptr) except NULL

cdef int PyMapping_Next(object p, Py_ssize_t *ppos, PyObject* *pkey, PyObject* *pval) except -1

#======== Public Mapping Operations ========

cpdef object associateKeyValue(object d, object key, object value, object factory=*)

cpdef object assoc_in(object d, object keys, object value, object factory=*)

cdef object c_dissociatePile(object d, object keys, object factory=*)

cpdef object get_in(object keys, object coll, object default=*, object no_default=*)

cpdef object filterItem(object predicate, object d, object factory=*)

cpdef object mapItem(object func, object d, object factory=*)

cpdef object filterKey(object predicate, object d, object factory=*)

cpdef object mapKey(object func, object d, object factory=*)

cdef object c_merge(object dicts, object factory=*)

cdef object c_merge_with(object func, object dicts, object factory=*)

cpdef object update_in(object d, object keys, object func, object default=*, object factory=*)

cpdef object filterValue(object predicate, object d, object factory=*)

cpdef object mapValue(object func, object d, object factory=*)

#======== Aliases ========

from humpyToolz.dicttoolz cimport (
	associateKeyValue as assoc, c_dissociatePile as c_dissoc, filterItem as itemfilter, filterKey as keyfilter, filterValue as valfilter,
	mapItem as itemmap, mapKey as keymap, mapValue as valmap)
