# Ed Callaghan driving cborg-coder
# Local reimplementation of messaging protocol
# May 2026

import struct
import ctypes

class MessagingProtocol:
    HEADER = 'LVHV'
    HEADER = [ctypes.c_char(c) for c in b'LVHV']
    TYPECODES = {
        str: 'C',
        int: 'I',
        bool: 'I',
        float: 'D',
        ctypes.c_char: 'C',
        ctypes.c_int: 'I',
        ctypes.c_uint: 'U',
        ctypes.c_float: 'F',
        ctypes.c_double: 'D',
    }
    FORMATS = {
        str: 'c',
        int: 'i',
        bool: 'i',
        float: 'd',
        ctypes.c_char: 'c',
        ctypes.c_int: 'i',
        ctypes.c_uint: 'I',
        ctypes.c_float: 'f',
        ctypes.c_double: 'd',
        'C': 'c',
        'I': 'i',
        'F': 'f',
        'U': 'I',
        'D': 'd',
    }
    INVERSE_TYPECODES = {
        'C': ctypes.c_char,
        'I': ctypes.c_int,
        'U': ctypes.c_uint,
        'F': ctypes.c_float,
        'D': ctypes.c_double,
    }

    @staticmethod
    def encode_message(*items):
        blocks = []
        for item in items:
            if isinstance(item, (list, tuple)):
                blocks.append(item)
            else:
                blocks.append([item])

        payload = struct.pack('I', len(blocks))
        for block in blocks:
            val = block[0]
            # Handle strings by splitting into characters
            if isinstance(val, str):
                # If the block is just a single string, treat it as a character block
                if len(block) == 1:
                    # Special case: we want to send the string as a block of chars
                    # We convert the item to a list of chars if it's a string
                    # but encode_message takes *items, so if item was a string, 
                    # we treat the whole string as the block.
                    processed_block = list(val)
                    _type = str
                else:
                    processed_block = block
                    _type = type(val)
            else:
                processed_block = block
                _type = type(val)

            typecode = MessagingProtocol.TYPECODES[_type]
            fmt = '%d%s' % (len(processed_block), MessagingProtocol.FORMATS[_type])
            payload += struct.pack('c', typecode.encode())
            payload += struct.pack('I', len(processed_block))
            
            packable = []
            for x in processed_block:
                if isinstance(x, str):
                    packable.append(x.encode('ascii'))
                elif hasattr(x, 'value'):
                    packable.append(x.value)
                else:
                    packable.append(x)
            payload += struct.pack(fmt, *packable)
        return payload

    @staticmethod
    def decode_message(buff):
        lo = 0
        hi = 4
        if len(buff) < 4: return []
        nblocks = struct.unpack('I', buff[lo:hi])[0]
        lo = hi
        rvs = []
        for i in range(nblocks):
            if lo + 1 > len(buff): break
            typecode = buff[lo:lo+1].decode()
            key = MessagingProtocol.FORMATS.get(typecode)
            if not key: break
            lo += 1
            if lo + 4 > len(buff): break
            count = struct.unpack('I', buff[lo:lo+4])[0]
            lo += 4
            fmt = '%d%s' % (count, key)
            size = struct.calcsize(fmt)
            if lo + size > len(buff): break
            unpacked = struct.unpack(fmt, buff[lo:lo+size])
            
            if typecode == 'C':
                unpacked = tuple(b.decode('ascii') for b in unpacked)
            
            rvs.append(unpacked)
            lo += size
        return rvs

    @staticmethod
    def decode_and_verify(buff):
        blocks = MessagingProtocol.decode_message(buff)
        if not blocks:
            return None
        
        # The first block must be the header
        header_block = blocks[0]
        
        # Check against MessagingProtocol.HEADER
        expected_header = [h.value if hasattr(h, 'value') else h for h in MessagingProtocol.HEADER]
        
        # header_block is a tuple of strings/bytes from decode_message
        actual_header = [c if isinstance(c, bytes) else c.encode('ascii') for c in header_block]
        
        if actual_header != expected_header:
            return None
            
        return blocks[1:]
