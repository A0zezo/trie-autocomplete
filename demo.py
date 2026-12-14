"""Autocomplete cost: trie lookups against a linear scan over the same words."""
import random
import string
import time

from trie import Trie

rng = random.Random(0)
words = set()
while len(words) < 50000:
    words.add("".join(rng.choice(string.ascii_lowercase) for _ in range(rng.randint(3, 12))))
pairs = [(word, float(rng.randint(1, 10000))) for word in words]

t0 = time.perf_counter()
trie = Trie().build(pairs)
build_ms = (time.perf_counter() - t0) * 1000
print(f"{len(words)} words, {trie.nodes} trie nodes, built in {build_ms:.0f} ms")
print(f"nodes per word: {trie.nodes / len(words):.2f} (shared prefixes save the rest)")

prefixes = ["a", "ab", "abc", "s", "st", "str", "zz", "q"]
print()
print(f"{'prefix':>8}{'matches':>10}{'trie ms':>10}{'scan ms':>10}{'top 3':>40}")
words_list = list(pairs)
for prefix in prefixes:
    t0 = time.perf_counter()
    top = trie.completions(prefix, k=3)
    trie_ms = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    matches = [(word, weight) for word, weight in words_list if word.startswith(prefix)]
    matches.sort(key=lambda item: -item[1])
    scan_ms = (time.perf_counter() - t0) * 1000
    shown = ", ".join(f"{word}({int(weight)})" for word, weight in top[:3])
    print(f"{prefix:>8}{trie.count_prefix(prefix):>10}{trie_ms:>10.2f}{scan_ms:>10.1f}   {shown}")

print()
print("the same prefix many times, which is what a search box does")
t0 = time.perf_counter()
for _ in range(200):
    trie.completions("st", k=5)
trie_us = (time.perf_counter() - t0) / 200 * 1e6
t0 = time.perf_counter()
for _ in range(20):
    matches = [(word, weight) for word, weight in words_list if word.startswith("st")]
    matches.sort(key=lambda item: -item[1])
scan_us = (time.perf_counter() - t0) / 20 * 1e6
print(f"  200 trie queries: {trie_us:.0f} us each")
print(f"  20 scan queries:  {scan_us:.0f} us each ({scan_us / trie_us:.0f}x slower)")
