"""Build a ZipIR blob that makes the Magic Remote send an RC-6 (mode 0) code, for send_zipir

Run it on the TV next to decode_ir_codesets.py, it uses LG's own decoder library (libqs_zipir).
The ZipIR format isn't documented, so this doesn't encode the code itself: it mutates a
known RC-6 blob until LG's decoder turns it into exactly the requested code.

Usage: python3 make_rc6_zipir.py <address> <command> [seconds per attempt] [attempts]
  ie   python3 make_rc6_zipir.py 0x04 0xc7
It usually takes a few seconds to a few minutes. Prints the zipir value to use in the config.
"""
import binascii
import ctypes
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import decode_ir_codesets as decoder  # noqa: E402

# Power key of UEI codeset M4105 (Philips audio), RC-6 address 0x10 command 0x0c
SEED = (
    "030000004b1c1df168024d00010000000000000100021009000000000023ffff00000025000000"
    "ad93104a34ca6c5343781bc61b49925c72491b91c9024d8026a8145125b80d3892dc1145"
)
SEED_NAME = b"M4105"
DATA_START = 41  # the bytes before are the header and the carrier frequency
UNIT = 444
LEADER = 2668


def rc6_timings(address, command, gap):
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
        timings[-1] = gap  # a trailing space merges into the gap
    else:
        timings.append(gap)
    return timings


def decode(lib, blob):
    """Return (frames, carrier period, duty cycle, make timings, repeat timings) of key 0, or None"""
    loaded = ctypes.create_string_buffer(256)
    if lib.IRB_LoadCodeset(SEED_NAME, bytes(blob), len(blob), loaded) < 1:
        return None
    result = None
    pointer = lib.IRB_getZipIRWaveform(SEED_NAME, 0, 0)
    if pointer:
        wave = ctypes.cast(pointer, ctypes.POINTER(decoder.Waveform)).contents
        durations = wave.durations[:wave.duration_count]

        def timings(indexes, count):
            return [durations[i] if 0 <= i < len(durations) else -1 for i in indexes[:count]]

        result = (wave.frames, wave.carrier_period, wave.duty_cycle,
                  timings(wave.make, wave.make_count), timings(wave.repeat, wave.repeat_count))
        lib.IRB_freeZipIRWaveform(ctypes.c_void_p(pointer))
    lib.IRB_DeleteDownloadCode(SEED_NAME, loaded)
    return result


def halves_of(timings):
    halves, level = [], 1
    for duration in timings[:-1]:
        halves += [level] * max(1, int(round(duration / float(UNIT))))
        level ^= 1
    return halves


def cost(result, target, reference):
    """How far a decoded blob is from the target, 0 when it's exactly the target"""
    if result is None or not result[4]:
        return 10 ** 6
    frames, period, duty, make, repeat = result
    total = 0 if (frames, period, duty) == reference[:3] else 1000
    total += 50 * len(make)
    got, wanted = halves_of(repeat), halves_of(target)
    total += 4 * abs(len(got) - len(wanted)) + sum(1 for a, b in zip(got, wanted) if a != b)
    total += 3 * abs(len(repeat) - len(target)) + 2 * sum(1 for a, b in zip(repeat, target) if a != b)
    return total


def search(lib, seed, target, reference, seconds):
    best = bytearray(seed)
    best_cost = cost(reference, target, reference)
    deadline = time.time() + seconds
    while best_cost and time.time() < deadline:
        candidate = bytearray(best)
        for _ in range(random.choice([1, 1, 1, 2, 2, 3])):
            i = random.randrange(DATA_START, len(seed) - 2)
            if random.random() < 0.6:
                candidate[i] ^= 1 << random.randrange(8)
            else:
                candidate[i] = random.randrange(256)
        candidate_cost = cost(decode(lib, candidate), target, reference)
        if candidate_cost <= best_cost:
            best, best_cost = candidate, candidate_cost
    return best, best_cost


def main():
    if len(sys.argv) < 3:
        print("Usage: python3 %s <address> <command> [seconds per attempt] [attempts]" % sys.argv[0])
        sys.exit(1)
    address, command = int(sys.argv[1], 0), int(sys.argv[2], 0)
    seconds = float(sys.argv[3]) if len(sys.argv) > 3 else 60
    attempts = int(sys.argv[4]) if len(sys.argv) > 4 else 10

    lib = ctypes.CDLL(decoder.LIBRARY)
    lib.IRB_getZipIRWaveform.restype = ctypes.c_void_p
    lib.IRB_Init(0)
    seed = bytearray(binascii.unhexlify(SEED))
    reference = decode(lib, seed)
    if reference is None or reference[4] != rc6_timings(0x10, 0x0c, reference[4][-1]):
        print("The decoder library doesn't decode the seed as expected, can't continue")
        sys.exit(1)
    target = rc6_timings(address, command, reference[4][-1])

    for attempt in range(1, attempts + 1):
        print("Attempt %d/%d (up to %d seconds)..." % (attempt, attempts, seconds))
        sys.stdout.flush()
        blob, blob_cost = search(lib, seed, target, reference, seconds)
        if blob_cost == 0:
            print("Found RC-6 address 0x%02x command 0x%02x, use this in send_zipir:" % (address, command))
            print('"zipir": "%s"' % binascii.hexlify(bytes(blob)).decode("ascii"))
            return
    print("Not found, try again with more attempts or more seconds")
    sys.exit(1)


if __name__ == "__main__":
    main()
