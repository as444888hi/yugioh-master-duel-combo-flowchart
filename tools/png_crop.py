import struct, zlib, sys, os

def read_png(path):
    data = open(path, 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    pos = 8
    chunks = []
    ihdr = None
    while pos < len(data):
        length = struct.unpack('>I', data[pos:pos+4])[0]
        ctype = data[pos+4:pos+8]
        body = data[pos+8:pos+8+length]
        crc = data[pos+8+length:pos+12+length]
        pos += 12 + length
        if ctype == b'IHDR':
            ihdr = struct.unpack('>IIBBBBB', body)
        elif ctype == b'IDAT':
            chunks.append(body)
        elif ctype == b'IEND':
            break
    width, height, depth, color, comp, filt, inter = ihdr
    assert depth == 8 and color == 2 and inter == 0, ihdr
    raw = zlib.decompress(b''.join(chunks))
    bpp = 3
    stride = width * bpp
    rows = []
    prev = bytearray(stride)
    p = 0
    for _ in range(height):
        f = raw[p]; p += 1
        line = bytearray(raw[p:p+stride]); p += stride
        if f == 0:
            pass
        elif f == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i-bpp]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                b = prev[i]
                line[i] = (line[i] + ((a + b) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i-bpp] if i >= bpp else 0
                pp = a + b - c
                pa, pb, pc = abs(pp-a), abs(pp-b), abs(pp-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        else:
            raise ValueError('bad filter %d' % f)
        rows.append(bytes(line))
        prev = line
    return width, height, rows

def chunk(ctype, body):
    return struct.pack('>I', len(body)) + ctype + body + struct.pack('>I', zlib.crc32(ctype + body) & 0xffffffff)

def write_png(path, width, height, rows):
    raw = b''.join(b'\x00' + row for row in rows)
    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
    out += chunk(b'IDAT', zlib.compress(raw, 9))
    out += chunk(b'IEND', b'')
    open(path, 'wb').write(out)

def crop_scale(src, dst, x, y, w, h, scale=4):
    sw, sh, rows = read_png(src)
    x = max(0, min(x, sw-1)); y = max(0, min(y, sh-1))
    w = min(w, sw-x); h = min(h, sh-y)
    out_rows = []
    for yy in range(y, y+h):
        row = rows[yy]
        scaled = bytearray()
        for xx in range(x, x+w):
            px = row[xx*3:xx*3+3]
            scaled.extend(px * scale)
        out_rows.extend([bytes(scaled)] * scale)
    write_png(dst, w*scale, h*scale, out_rows)
    print(dst, w*scale, h*scale)

if __name__ == '__main__':
    src = sys.argv[1]
    for spec in sys.argv[2:]:
        name, x, y, w, h = spec.split(':')
        crop_scale(src, os.path.join(os.path.dirname(src), name + '.png'), int(x), int(y), int(w), int(h), 4)
