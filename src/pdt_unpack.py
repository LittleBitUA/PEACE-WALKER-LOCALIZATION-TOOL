r"""Unpack the Metal Gear Solid: Peace Walker (PC) .PDT containers.

    python pdt_unpack.py                 unpack every .PDT the game ships
    python pdt_unpack.py STAGEDAT        just the one whose PSP name matches
    python pdt_unpack.py <file.PDT>      an explicit path

Output goes to `output\PDT_UNPACKED\<PSPNAME>` beside the program - never into
the game directory.  Each entity is written as <index>_<hash>.<ext>, where the
extension is guessed from the payload magic, plus a `contents.tsv` index.

See pdt.py for the container format and the three-layer cipher.
"""
from __future__ import annotations

import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import pdt
import pwpaths
import pwcrypt
import qar

GAME = pwpaths.find_game() or ''
OUT_ROOT = os.path.join(pwpaths.default_output(), 'PDT_UNPACKED')

# strcode -> the original PSP file name (see project_pdt_container memory)
NAMES = {0x9645FA: 'STAGEDAT.PDT', 0x01112D: 'BGM.PDT',
         0xB2B2A8: 'VOICEBF.PDT', 0xB2B475: 'VOICEPS.PDT',
         0xB2B4B6: 'VOICERT.PDT'}

MAGIC_EXT = [
    (b'\x89PNG', 'png'), (b'DDS ', 'dds'), (b'XPR2', 'xpr'),
    (b'OggS', 'ogg'), (b'RIFF', 'wav'), (b'\x00\x01\x00\x00', 'ttf'),
    (b'oEbN', 'nbeo'), (b'.noc', 'cachelist'), (b'GIMC', 'gim'),
    (b'MIG.', 'gim'), (b'\x7fELF', 'elf'), (b'PGF0', 'pgf'),
    (b'BWFON', 'bwfon'),
]


def guess_ext(d: bytes) -> str:
    for sig, ext in MAGIC_EXT:
        if d.startswith(sig):
            return ext
    if d[:2] == b'\x1f\x8b':
        return 'gz'
    printable = sum(1 for b in d[:256] if 9 <= b <= 13 or 32 <= b < 127)
    if len(d) >= 16 and printable >= len(d[:256]) * 0.95:
        return 'txt'
    return 'bin'


def unpack(path: str, out_root: str = OUT_ROOT, deep: bool = True) -> str:
    fn = os.path.basename(path)
    size = os.path.getsize(path)
    with open(path, 'rb') as f:
        head = f.read(0x40000)
    hdr = pdt.read_header(pwcrypt.decrypt(head, fn))
    if not hdr['ok']:
        raise SystemExit('%s: layer-2 magic missing - not a PDT' % fn)

    need = hdr['lookup'] + hdr['count'] * 16
    with open(path, 'rb') as f:
        table_raw = f.read(need + 4096)
    dec_tables = pwcrypt.decrypt(table_raw, fn)
    hdr = pdt.read_header(dec_tables)
    ents = pdt.read_tables(dec_tables, hdr)

    stem = NAMES.get(struct.unpack('<I', bytes.fromhex(os.path.splitext(fn)[0]))[0]
                     if False else 0, None)
    try:
        code = int(os.path.splitext(fn)[0], 16)
    except ValueError:
        code = 0
    stem = NAMES.get(code, os.path.splitext(fn)[0])
    out = os.path.join(out_root, os.path.splitext(stem)[0])
    os.makedirs(out, exist_ok=True)

    print('%s -> %s   (%d entities, %.1f MB, cipher %s)'
          % (fn, stem, hdr['count'], size / 1e6, type(hdr['state']).__name__),
          flush=True)

    ok = bad = qars = tex = 0
    rows = []
    with open(path, 'rb') as f:
        for i, e in enumerate(ents):
            f.seek(e['pos'])
            blob = f.read(e['size'])
            if len(blob) < e['size']:
                bad += 1
                continue
            seg = pwcrypt.decrypt(blob, fn)          # the stream RESTARTS here
            b = bytearray(seg)
            hdr['dec'](b, 0, len(b), pdt.fresh_cipher(hdr))
            declared = struct.unpack_from('<I', b, 0)[0]
            try:
                data = zlib.decompress(bytes(b[4:]))
            except Exception:
                try:
                    data = zlib.decompressobj().decompress(bytes(b[4:]))
                except Exception:
                    bad += 1
                    rows.append((i, e['hash'], e['pos'], e['size'], 0, 0, 'FAILED'))
                    continue
            ext = guess_ext(data)
            name = '%04d_%08X.%s' % (i, e['hash'], ext)
            open(os.path.join(out, name), 'wb').write(data)
            ok += 1
            rows.append((i, e['hash'], e['pos'], e['size'], declared, len(data),
                         name if declared == len(data) else name + '  LEN-MISMATCH'))
            if deep:
                n_q, n_t = _dig(data, out, '%04d_%08X' % (i, e['hash']))
                qars += n_q
                tex += n_t
            if ok % 50 == 0:
                print('   ... %d/%d' % (ok, hdr['count']), flush=True)

    with open(os.path.join(out, 'contents.tsv'), 'w', encoding='utf-8') as fh:
        fh.write('index\thash\toffset\tcompressed\tdeclared\tinflated\tfile\n')
        for r in rows:
            fh.write('%d\t%08X\t%d\t%d\t%d\t%d\t%s\n' % r)

    print('   inflated %d, failed %d' % (ok, bad), flush=True)
    if deep:
        print('   QAR sub-archives %d, textures %d' % (qars, tex), flush=True)
    print('   -> %s' % out, flush=True)
    return out


def _dig(data: bytes, out: str, stem: str):
    """Follow the chain that actually leads to the pictures.

    An entity is not a texture. The DDS files sit three levels down:

        .PDT entity  ->  QAR sub-archive  ->  .txp member  ->  DDS

    Without this step the unpacker writes 557 opaque blobs and no images at
    all, which is exactly what it used to do.
    """
    items = qar.parse(data)
    if not items:
        return 0, _rip_dds(data, out, stem)
    d = os.path.join(out, stem + '_qar')
    os.makedirs(d, exist_ok=True)
    n_tex = 0
    for it in items:
        member = data[it['off']:it['off'] + it['size']]
        open(os.path.join(d, it['name']), 'wb').write(member)
        n_tex += _rip_dds(member, d, os.path.splitext(it['name'])[0])
    return 1, n_tex


def _rip_dds(blob: bytes, out: str, stem: str) -> int:
    """Every embedded DDS, byte for byte as it sits in the container.

    The textures carry a real DDS header, so scanning for the magic is exact -
    no need to decode the .txp master table to find them.
    """
    n = 0
    for m in re.finditer(b'DDS ', blob):
        i = m.start()
        if i + 128 > len(blob):
            continue
        h, w = struct.unpack_from('<2I', blob, i + 12)
        fcc = blob[i + 84:i + 88]
        if fcc not in (b'DXT1', b'DXT3', b'DXT5'):
            continue
        if not (0 < w <= 8192 and 0 < h <= 8192):
            continue
        blk = 8 if fcc == b'DXT1' else 16
        size = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * blk
        if i + 128 + size > len(blob):
            continue
        d = os.path.join(out, stem + '_dds')
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, '%02d_%dx%d_%s.dds'
                          % (n, w, h, fcc.decode())), 'wb').write(
            blob[i:i + 128 + size])
        n += 1
    return n


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    todo = []
    if arg and os.path.isfile(arg):
        todo = [arg]
    else:
        for sub in ('EXLANG/disc0_rel', 'MLG/disc0_rel'):
            d = os.path.join(GAME, *sub.split('/'))
            if not os.path.isdir(d):
                continue
            for n in sorted(os.listdir(d)):
                if not n.lower().endswith('.pdt'):
                    continue
                try:
                    code = int(os.path.splitext(n)[0], 16)
                except ValueError:
                    continue
                if arg and arg.upper() not in NAMES.get(code, '').upper():
                    continue
                todo.append(os.path.join(d, n))
            if todo:
                break            # EXLANG and MLG hold the same archives
    if not todo:
        raise SystemExit('nothing to unpack')
    for p in todo:
        unpack(p)


if __name__ == '__main__':
    main()
