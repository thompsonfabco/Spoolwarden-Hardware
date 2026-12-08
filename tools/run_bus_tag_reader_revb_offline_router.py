#!/usr/bin/env python3
"""Run a local router with kernel-enforced socket denial (Linux/libseccomp).

No board data or telemetry may leave the process. This wrapper refuses to run
the requested program unless the filter is successfully installed and tested.
The filter is inherited by every subsequently created process and thread.
Usage: python3 tools/run_bus_tag_reader_revb_offline_router.py PROGRAM [ARGS...]
"""
import ctypes
import ctypes.util
import errno
import os
import socket
import sys


def deny_network():
    path=ctypes.util.find_library('seccomp')
    if not path:raise RuntimeError('libseccomp is required for offline execution')
    lib=ctypes.CDLL(path,use_errno=True)
    lib.seccomp_init.argtypes=[ctypes.c_uint32];lib.seccomp_init.restype=ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes=[ctypes.c_char_p];lib.seccomp_syscall_resolve_name.restype=ctypes.c_int
    lib.seccomp_rule_add.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint]
    lib.seccomp_load.argtypes=[ctypes.c_void_p]
    lib.seccomp_release.argtypes=[ctypes.c_void_p]
    context=lib.seccomp_init(0x7fff0000)  # SCMP_ACT_ALLOW
    if not context:raise RuntimeError('seccomp initialization failed')
    try:
        # Block creation and use of sockets, including inherited network FDs.
        for name in ['socket','socketpair','connect','accept','accept4','bind',
                     'listen','sendto','sendmsg','sendmmsg','recvfrom','recvmsg',
                     'recvmmsg','io_uring_setup']:
            number=lib.seccomp_syscall_resolve_name(name.encode())
            if number >= 0 and lib.seccomp_rule_add(context,0x00050000|errno.EPERM,number,0):
                raise RuntimeError('Could not deny '+name)
        if lib.seccomp_load(context):raise RuntimeError('seccomp filter load failed')
    finally:lib.seccomp_release(context)
    for family in [socket.AF_INET,socket.AF_INET6,socket.AF_UNIX]:
        try:
            probe=socket.socket(family,socket.SOCK_STREAM)
        except PermissionError:pass
        else:
            probe.close();raise RuntimeError('socket-denial verification failed')
    print('OFFLINE ENFORCED: kernel denies IPv4, IPv6, Unix sockets and network operations.',flush=True)


if __name__=='__main__':
    if len(sys.argv)<2:raise SystemExit(__doc__)
    deny_network()
    # No router process inherits ambient proxy configuration or non-stdio FDs.
    for key in list(os.environ):
        if key.lower().endswith('_proxy'):os.environ.pop(key)
    os.closerange(3,65536)
    os.execvp(sys.argv[1],sys.argv[1:])
