#!/usr/bin/env python3
# WHY: decisive check whether the class that crashed the UFC beta
# (com.google.android.finsky.externalreferrer.IGetInstallReferrerService$Stub)
# actually EXISTS as a class_def in the installed APK's dex, or is only a
# string reference. Parses the dex format directly (no dexdump on this arch).
import os, signal, struct, sys

signal.signal(36, signal.SIG_IGN)  # lab rule: signal 36 TERMINATEs children

TARGET = 'Lcom/google/android/finsky/externalreferrer/IGetInstallReferrerService$Stub;'
PROXY  = 'Lcom/google/android/finsky/externalreferrer/IGetInstallReferrerService$Stub$Proxy;'
IFACE  = 'Lcom/google/android/finsky/externalreferrer/IGetInstallReferrerService;'

def u4(b, o): return struct.unpack_from('<I', b, o)[0]

def parse(path):
    with open(path, 'rb') as f:
        b = f.read()
    if b[:4] != b'dex\n':
        return None, path + ' is not a dex file'
    string_ids_size, string_ids_off = u4(b, 0x38), u4(b, 0x3C)
    type_ids_size, type_ids_off = u4(b, 0x40), u4(b, 0x44)
    class_defs_size, class_defs_off = u4(b, 0x60), u4(b, 0x64)

    # string data: each string_id points to uleblen len + MUTF-8 data
    def string_at(sidx):
        off = u4(b, string_ids_off + sidx * 4)
        # uleb128 length
        shift = 0; length = 0
        while True:
            byte = b[off]; off += 1
            length |= (byte & 0x7F) << shift
            if not (byte & 0x80): break
            shift += 7
        end = b.index(b'\x00', off)
        return b[off:end].decode('utf-8', 'replace')

    types = [string_at(u4(b, type_ids_off + i * 4)) for i in range(type_ids_size)]
    defined = set()
    for i in range(class_defs_size):
        cdoff = class_defs_off + i * 32
        class_idx = u4(b, cdoff)
        defined.add(types[class_idx])
    return defined, {'classes': len(defined), 'types': len(types)}

for path in sys.argv[1:]:
    defined, info = parse(path)
    if defined is None:
        print(f'{path}: {info}')
        continue
    print(f'== {os.path.basename(path)}: {info["classes"]} class_defs, {info["types"]} types ==')
    for name, label in ((TARGET, 'Stub'), (PROXY, 'Stub$Proxy'), (IFACE, 'interface')):
        print(f'   DEFINED class_def {label:>9}: {name in defined}   ({name})')
    refr = sorted(t for t in info and defined if t.startswith('Lcom/android/installreferrer'))
    refs = sorted(types_prefix for types_prefix in [])  # no-op keep lint calm
    for c in refr[:12]:
        print(f'   installreferrer class_def: {c}')
    print()