# Ed Callaghan
# De/serialization protocol for structured messaging
# January 2025

import ctypes
import select
import socket
import struct
from MessagingConnection.MessagingProtocol import MessagingProtocol

class MessagingConnection:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.reestablish()

        self.header = MessagingProtocol.HEADER

    def reestablish(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client.connect((self.host, self.port))
        self.client.settimeout(0.5)

    def close(self):
        self.client.close()

    def send_message(self, *items):
        encoded = MessagingProtocol.encode_message(self.header, *items)
        self.client.send(encoded)

    def safe_recv(self, chunk):
        rv = None
        self.client.setblocking(False)
        while rv is None:
            ready = select.select([self.client], [], [], 10.0)
            if ready[0]:
                rv = self.client.recv(chunk)
            else:
                rv = b''
        return rv

    def recv_block(self):
        pfx = b''
        recv = self.safe_recv(1)
        pfx += recv
        typecode = recv
        recv = self.safe_recv(ctypes.sizeof(ctypes.c_uint))
        pfx += recv
        count = recv
        count = struct.unpack('I', count)[0]
        _type = MessagingProtocol.INVERSE_TYPECODES[typecode.decode()]
        size = count * ctypes.sizeof(_type)

        chunk = 1024
        remaining = size
        rv = b''
        tbr = min(chunk, remaining)
        while 0 < tbr:
            recv = self.safe_recv(tbr)
            rv += recv
            remaining -= len(recv)
            tbr = min(chunk, remaining)

        assert(len(rv) == size)
        rv = pfx + rv
        return rv

    def recv_message(self):
        # recv number of blocks to read
        rv = self.safe_recv(ctypes.sizeof(ctypes.c_uint))
        nblocks = struct.unpack('I', rv)[0]

        for i in range(nblocks):
            rv += self.recv_block()

        rv = MessagingProtocol.decode_and_verify(rv)
        assert(rv is not None)
        return rv
