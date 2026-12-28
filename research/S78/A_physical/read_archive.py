"""Read 7z files without extracting filesystem member paths; Linux libarchive."""
from ctypes import *
from ctypes.util import find_library
L=CDLL(find_library("archive"))
def fun(name,restype,argtypes):
    obj=getattr(L,name); obj.restype=restype; obj.argtypes=argtypes
    return obj
new=fun("archive_read_new",c_void_p,[])
all_filters=fun("archive_read_support_filter_all",c_int,[c_void_p])
all_formats=fun("archive_read_support_format_all",c_int,[c_void_p])
openf=fun("archive_read_open_filename",c_int,[c_void_p,c_char_p,c_size_t])
nextheader=fun("archive_read_next_header",c_int,[c_void_p,POINTER(c_void_p)])
path=fun("archive_entry_pathname",c_char_p,[c_void_p])
size=fun("archive_entry_size",c_longlong,[c_void_p])
data=fun("archive_read_data",c_ssize_t,[c_void_p,c_void_p,c_size_t])
skip=fun("archive_read_data_skip",c_int,[c_void_p])
free=fun("archive_read_free",c_int,[c_void_p])
error=fun("archive_error_string",c_char_p,[c_void_p])
def files(source, read=True):
    a=new()
    def _ok(r):
        if r != 0: raise IOError((r,error(a)))
    try:
        _ok(all_filters(a)); _ok(all_formats(a)); _ok(openf(a,str(source).encode(),1<<16))
        ent=c_void_p()
        while True:
            r=nextheader(a,byref(ent))
            if r==1: break
            _ok(r)
            name=path(ent).decode("utf-8")
            n=size(ent)
            if not read:
                yield name,n
                _ok(skip(a));continue
            if not name.lower().endswith(".txt"):
                _ok(skip(a));continue
            if not 0<n<25_000_000: raise ValueError((name,n))
            b=create_string_buffer(n)
            off=0
            while off<n:
                rr=data(a,byref(b,off),n-off)
                if rr<=0: raise IOError((rr,error(a)))
                off+=rr
            yield name,b.raw
    finally: free(a)
if __name__=="__main__":
    import sys
    for n,s in files(sys.argv[1],read=False): print(n,s)
