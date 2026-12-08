"""Measure Python reference performance without including corpus generation."""
import argparse
import json
import platform
from random import Random
from statistics import median
from time import perf_counter

from .reference import Cipher


def measure(operation, inputs, repeats):
    samples = []
    for _ in range(repeats):
        start = perf_counter()
        for item in inputs:
            operation(item)
        samples.append((perf_counter() - start) / len(inputs))
    return {"median_us_per_operation": median(samples) * 1e6,
            "samples_us_per_operation": [sample * 1e6 for sample in samples]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", type=int, default=100)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--rounds", type=int, default=12)
    parser.add_argument("--seed", type=int, default=256)
    args = parser.parse_args()
    if args.blocks < 1 or args.repeats < 1 or not 1 <= args.rounds <= 12:
        parser.error("blocks and repeats must be positive and rounds must be 1–12")
    rng = Random(args.seed)
    keys = [rng.randbytes(32) for _ in range(args.blocks)]
    plain = [rng.randbytes(32) for _ in range(args.blocks)]
    cipher = Cipher(keys[0], args.rounds)
    encrypted = [cipher.encrypt(block) for block in plain]
    assert cipher.decrypt(encrypted[0]) == plain[0]
    print(json.dumps({
        "parameters": vars(args),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "processor": platform.processor(),
        "key_expansion": measure(lambda key: Cipher(key, args.rounds), keys, args.repeats),
        "encrypt": measure(cipher.encrypt, plain, args.repeats),
        "decrypt": measure(cipher.decrypt, encrypted, args.repeats),
    }, indent=2))


if __name__ == "__main__":
    main()
