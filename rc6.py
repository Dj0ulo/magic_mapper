"""Build a ZipIR blob that makes the Magic Remote send an RC-6 (mode 0) code, used by send_rc6

Runs anywhere (Python 2.7 or 3), it doesn't need the TV.

Usage: python3 rc6.py <address> <command>
  ie   python3 rc6.py 0x04 0xc7
Prints the zipir value to use with send_zipir.

ZipIR layout, as read by LG's decoder (libqs_zipir), all fields MSB first, from byte 38:
  4 bits    0
  4 bits    0 (codeset type)
  12 bits   carrier period, in 10 ns
  4 bits    duty cycle / 10
  6 bits    durations - 1
  4 bits    how many of the durations are long
  16 bits   each long duration / 8, then 12 bits each other duration / 4 (microseconds)
  6 bits    phrases - 1
  2 bits    phrase length width - 3
            each phrase length - 1
            the phrases, each symbol an index in the durations
  10 bits   parts - 1
  3 bits    part length width - 3
            each part length - 1
            the parts, each token an index in the phrases
Then, at the byte given by header byte 29 (counted from byte 38), the key record:
  4 bits    0, 4 bits frames - 1, 3 bits make/repeat/break present, then their part indexes
Header byte 4 is the length of the whole blob (the remote ignores blobs where it's wrong),
header byte 35 the length of everything from byte 38.
"""
import binascii
import sys

HEADER = binascii.unhexlify(
    "030000004b1c1df168024d00010000000000000100021009000000000023ffff00000025000000")
DATA_START = 38
TOTAL_LENGTH_BYTE = 4
KEY_OFFSET_BYTE = 29
LENGTH_BYTE = 35
CARRIER_PERIOD = 2777  # 36 kHz
DUTY_CYCLE = 30
UNIT = 444
LEADER = 2668
GAP = 83608
PHRASE_SIZE = 4


def rc6_timings(address, command):
    """Alternating mark/space durations of an RC-6 mode 0 frame, ending with the gap"""
    halves = [1] * 6 + [0] * 2 + [1, 0]  # leader, start bit
    halves += [0, 1] * 3  # mode 0
    halves += [0, 0, 1, 1]  # trailer bit (toggle 0), twice as long
    for value in (address, command):
        for i in range(7, -1, -1):
            halves += [1, 0] if (value >> i) & 1 else [0, 1]
    timings, level, count = [], halves[0], 0
    for half in halves:
        if half == level:
            count += 1
        else:
            timings.append(count * UNIT)
            level, count = half, 1
    timings.append(count * UNIT)
    timings[0] = LEADER
    if level == 0:
        timings[-1] = GAP  # a trailing space merges into the gap
    else:
        timings.append(GAP)
    return timings


def width(count):
    """Bits needed to store an index below count"""
    return max(1, (count - 1).bit_length())


class BitWriter(object):
    def __init__(self):
        self.bits = []

    def write(self, value, size):
        self.bits += [(value >> i) & 1 for i in range(size - 1, -1, -1)]

    def align(self):
        self.bits += [0] * (-len(self.bits) % 8)

    def to_bytes(self):
        self.align()
        return bytearray(int("".join(str(bit) for bit in self.bits[i:i + 8]), 2)
                         for i in range(0, len(self.bits), 8))


def encode(timings):
    """ZipIR blob sending timings (the last one being the gap) as the repeat frame of key 0"""
    durations = [timings[-1]] + sorted(set(timings[:-1]), reverse=True)
    symbols = [durations.index(duration) for duration in timings[:-1]] + [0]
    phrases, tokens = [], []
    for i in range(0, len(symbols), PHRASE_SIZE):
        phrase = symbols[i:i + PHRASE_SIZE]
        if phrase not in phrases:
            phrases.append(phrase)
        tokens.append(phrases.index(phrase))

    out = BitWriter()
    out.write(0, 4)
    out.write(0, 4)
    out.write(CARRIER_PERIOD, 12)
    out.write(DUTY_CYCLE // 10, 4)
    out.write(len(durations) - 1, 6)
    out.write(1, 4)  # only the gap is long
    out.write(durations[0] // 8, 16)
    for duration in durations[1:]:
        out.write(duration // 4, 12)

    out.write(len(phrases) - 1, 6)
    length_bits = max(3, width(PHRASE_SIZE))
    out.write(length_bits - 3, 2)
    for phrase in phrases:
        out.write(len(phrase) - 1, length_bits)
    for phrase in phrases:
        for symbol in phrase:
            out.write(symbol, width(len(durations)))

    # Two identical parts, like LG's own blobs
    out.write(1, 10)
    part_bits = max(3, width(len(tokens)))
    out.write(part_bits - 3, 3)
    out.write(len(tokens) - 1, part_bits)
    out.write(len(tokens) - 1, part_bits)
    for _ in range(2):
        for token in tokens:
            out.write(token, width(len(phrases)))

    out.align()
    key_offset = len(out.bits) // 8
    out.write(0x1145, 16)  # 2 frames, repeat only, from part 0
    data = out.to_bytes()

    blob = bytearray(HEADER[:DATA_START]) + data
    blob[KEY_OFFSET_BYTE] = key_offset
    blob[LENGTH_BYTE] = len(data)
    blob[TOTAL_LENGTH_BYTE] = len(blob)
    return bytes(blob)


def zipir(address, command):
    """ZipIR blob, in hexadecimal, sending RC-6 mode 0 address/command"""
    if not (0 <= address <= 0xff and 0 <= command <= 0xff):
        raise ValueError("RC-6 address and command must be between 0 and 0xff")
    return binascii.hexlify(encode(rc6_timings(address, command))).decode("ascii")


def main():
    if len(sys.argv) != 3:
        print("Usage: python3 %s <address> <command>" % sys.argv[0])
        sys.exit(1)
    address, command = int(sys.argv[1], 0), int(sys.argv[2], 0)
    try:
        blob = zipir(address, command)
    except ValueError as e:
        print(str(e))
        sys.exit(1)
    print("RC-6 address 0x%02x command 0x%02x, use this in send_zipir:" % (address, command))
    print('"zipir": "%s"' % blob)


if __name__ == "__main__":
    main()
