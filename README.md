# trie-autocomplete

A prefix trie for autocomplete: insert with a weight, count matches for a prefix, and return the
top k by weight. Each node caches the best weight in its subtree, which is what lets a query skip
branches that cannot make the top k.

## Layout

```
trie/autocomplete.py  Trie with insert, build, count_prefix, completions, longest_prefix
tests/test_trie.py    8 tests: prefix counts, weight ordering, shared nodes, validation
demo.py              the runs whose output is below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
50000 words, 242733 trie nodes, built in 260 ms
nodes per word: 4.85 (shared prefixes save the rest)

  prefix   matches   trie ms   scan ms                                   top 3
       a      1919      0.24       4.6   akwlwdukipyq(10000), abewn(9992), ashzmvpsoxej(9989)
      ab        83      0.05       2.9   abewn(9992), abofp(9859), abzmvnzfe(9722)
     abc         3      0.01       3.0   abccunex(8967), abcn(1286), abcl(875)
       s      1911      0.20       3.5   spxibb(10000), swx(9987), sytbk(9981)
      st        61      0.04       3.1   stoj(9797), stav(9789), stbjs(9780)
     str         3      0.01       3.2   strikdfczm(4255), strtmswxxro(2273), strjipfyk(1665)
      zz        70      0.05       3.2   zzdww(9997), zzcbqto(9989), zzwzzh(9908)
       q      1907      0.21       3.5   qdopdqrsbt(9996), qdhxdhkhtle(9994), qboptqtfyovh(9989)

the same prefix many times, which is what a search box does
  200 trie queries: 32 us each
  20 scan queries:  2908 us each (92x slower)
```

`python -m pytest -q`:

```
8 passed in 0.01s
```

## What the numbers say

- 50,000 random words need 242,733 nodes, 4.85 per word, because shared prefixes are stored once.
- Top-3 completions are 0.01 to 0.24 ms for prefixes ranging from one character (about 1,900
  matches) to three (3 matches), against 2.9 to 4.6 ms for a linear scan with a sort over the same
  50,000 words.
- Repeating one prefix, which is what a search box does, is 32 us per query on the trie against
  2,908 us for the scan: 92x.
- The branch-and-bound prune matters at wide prefixes: without a cached subtree maximum, a one-letter
  prefix would walk all 1,919 matching words to sort them.

## Limits

- Weights are static. Real autocomplete mixes in recency, personalisation and popularity decay, none
  of which are here.
- No compression (radix or DAWG), no deletion, no fuzzy matching or typo tolerance.
- Ties in weight are broken by word text, so equal weights come back in alphabetical order rather
  than by any learned order.
- The demo's words are random strings, which makes the trie look better than it would on natural
  language where prefixes are longer and shallower.
