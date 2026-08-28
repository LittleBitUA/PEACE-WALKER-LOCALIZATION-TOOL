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
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import pdt
import pwpaths
import pwcrypt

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


def unpack(path: str, out_root: str = OUT_ROOT) -> str:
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

    ok = bad = 0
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
            if ok % 50 == 0:
                print('   ... %d/%d' % (ok, hdr['count']), flush=True)

    with open(os.path.join(out, 'contents.tsv'), 'w', encoding='utf-8') as fh:
        fh.write('index\thash\toffset\tcompressed\tdeclared\tinflated\tfile\n')
        for r in rows:
            fh.write('%d\t%08X\t%d\t%d\t%d\t%d\t%s\n' % r)

    print('   inflated %d, failed %d  -> %s' % (ok, bad, out), flush=True)
    return out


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
