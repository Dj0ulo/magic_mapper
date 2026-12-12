"""Decode the UEI IR codesets the TV sends to the Magic Remote, to find which key sends which IR code

Run it on the TV, it uses LG's own decoder library (libqs_zipir).
1. Capture the luna bus while setting up a device in the Device Connector:
     ls-monitor > /tmp/ir.log 2>&1
   Go through the setup (answering "No" to the power tests shows more codesets), then Ctrl+C
2. python3 decode_ir_codesets.py /tmp/ir.log

For every codeset it prints each key's carrier frequency, timings in microseconds,
and the protocol, address and command when it recognizes RC-5, RC-6 or NEC.
The key numbers are the ones to use with send_ir_codeset_key.
"""
import ctypes
import io
import json
import sys

LIBRARY = "/usr/lib/libqs_zipir.so.1"


class Waveform(ctypes.Structure):
    _fields_ = [
        ("frames", ctypes.c_int),
        ("duty_cycle", ctypes.c_int),
        ("carrier_period", ctypes.c_int),  # in 10 ns units
        ("duration_count", ctypes.c_int),
        ("durations", ctypes.POINTER(ctypes.c_int)),
        ("make_count", ctypes.c_int),
        ("make", ctypes.POINTER(ctypes.c_int)),
        ("repeat_count", ctypes.c_int),
        ("repeat", ctypes.POINTER(ctypes.c_int)),
        ("break_count", ctypes.c_int),
        ("break_", ctypes.POINTER(ctypes.c_int)),
    ]


def read_codesets(path):
    """Return {codeset name: ZipIR blob} from an ls-monitor capture, keeping the biggest blob of each"""
    codesets = {}
    with io.open(path, encoding="utf-8", errors="replace") as capture:
        for line in capture:
            if "sendUeiIrCmd" not in line or "zipIrCodes" not in line:
                continue
            try:
                payload = json.loads(line[line.index("{"):line.rindex("}") + 1])
            except ValueError:
                continue
            blob = bytearray(int(code, 16) for code in payload["zipIrCodes"].split())
            if payload.get("sendIrCommand") == "saveCodeSet":
                blob = blob[3:]  # starts with the codeset id
            elif payload.get("sendIrCommand") != "transferZipIr":
                continue
            if len(blob) < 0x18 or blob[0] != 3:
                continue
            name = "%c%04d" % (blob[10], (blob[0x16] << 8) | blob[0x17])
            if len(blob) > len(codesets.get(name, b"")):
                codesets[name] = bytes(blob)
    return codesets


def to_halves(timings, unit):
    """Turn alternating mark/space durations into a list of half-bit levels (1 = mark)"""
    halves = []
    level = 1
    for duration in timings:
        halves += [level] * int(round(duration / float(unit)))
        level ^= 1
    return halves


def bits_to_int(bits):
    return int("".join(str(bit) for bit in bits), 2)


def decode_rc6(timings, unit=444):
    if len(timings) < 4 or abs(timings[0] - 6 * unit) > unit or abs(timings[1] - 2 * unit) > unit:
        return None
    halves = to_halves(timings[2:-1], unit) + [0, 0]
    bits, index = [], 0
    while len(bits) < 21 and index + 2 < len(halves):
        width = 2 if len(bits) == 4 else 1  # the trailer bit is twice as long
        bits.append(1 if (halves[index], halves[index + width]) == (1, 0) else 0)
        index += 2 * width
    if len(bits) < 21:
        return None
    return "RC-6 mode %d address 0x%02x command 0x%02x" % (bits_to_int(bits[1:4]), bits_to_int(bits[5:13]), bits_to_int(bits[13:21]))


def decode_rc5(timings, unit=889):
    if not timings or abs(timings[0] - unit) > unit / 2 and abs(timings[0] - 2 * unit) > unit / 2:
        return None
    halves = [0] + to_halves(timings[:-1], unit) + [0]  # the first start bit begins with a space
    if len(halves) < 28:
        return None
    bits = [1 if (halves[i], halves[i + 1]) == (0, 1) else 0 for i in range(0, 28, 2)]
    return "RC-5 address 0x%02x command 0x%02x" % (bits_to_int(bits[3:8]), bits_to_int(bits[8:14]) | ((1 - bits[1]) << 6))


def decode_nec(timings):
    if len(timings) < 67 or abs(timings[0] - 9000) > 1000 or abs(timings[1] - 4500) > 600:
        return None
    bits = [1 if space > 1100 else 0 for space in timings[3:67:2]]
    values = [bits_to_int(list(reversed(bits[i:i + 8]))) for i in range(0, 32, 8)]
    return "NEC address 0x%02x 0x%02x command 0x%02x 0x%02x" % tuple(values)


def describe(timings):
    for decoder in (decode_rc6, decode_rc5, decode_nec):
        try:
            result = decoder(timings)
        except (IndexError, ValueError):
            result = None
        if result:
            return result
    return "unknown protocol"


def print_codeset(lib, name, blob):
    c_name = name.encode("ascii")
    loaded = ctypes.create_string_buffer(256)
    count = lib.IRB_LoadCodeset(c_name, blob, len(blob), loaded)
    print("== codeset %s (%d bytes)" % (name, len(blob)))
    if count < 1:
        print("  could not load it (%d)" % count)
        return
    for key in range(256):
        pointer = lib.IRB_getZipIRWaveform(c_name, key, 0)
        if not pointer:
            continue
        wave = ctypes.cast(pointer, ctypes.POINTER(Waveform)).contents
        durations = wave.durations[:wave.duration_count]

        def timings(indexes, count):
            return [durations[i] for i in indexes[:count] if 0 <= i < len(durations)]

        make = timings(wave.make, wave.make_count)
        repeat = timings(wave.repeat, wave.repeat_count)
        frequency = 100000000.0 / wave.carrier_period if wave.carrier_period else 0
        print("  key %d: %s, %.1f kHz" % (key, describe(make or repeat), frequency / 1000))
        if make:
            print("    make:   %s" % make)
        if repeat:
            print("    repeat: %s" % repeat)
        lib.IRB_freeZipIRWaveform(ctypes.c_void_p(pointer))
    lib.IRB_DeleteDownloadCode(c_name, loaded)


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 %s <ls-monitor capture>" % sys.argv[0])
        sys.exit(1)
    codesets = read_codesets(sys.argv[1])
    if not codesets:
        print("No codeset found, capture ls-monitor while setting up a device in the Device Connector")
        sys.exit(1)
    lib = ctypes.CDLL(LIBRARY)
    lib.IRB_getZipIRWaveform.restype = ctypes.c_void_p
    lib.IRB_Init(0)
    for name in sorted(codesets):
        print_codeset(lib, name, codesets[name])


if __name__ == "__main__":
    main()
