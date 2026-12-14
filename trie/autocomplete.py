"""A prefix trie for autocomplete: insert with a weight, look up by prefix, return the top k.

Each node stores the best weight in its subtree, which is what makes top-k cheap: a branch
whose best weight cannot beat the current k-th result is skipped entirely.
"""
from __future__ import annotations

import heapq


class _Node:
    __slots__ = ("children", "weight", "is_word", "best")

    def __init__(self):
        self.children: dict[str, "_Node"] = {}
        self.weight = 0.0
        self.is_word = False
        self.best = 0.0


class Trie:
    def __init__(self):
        self.root = _Node()
        self.words = 0
        self.nodes = 1

    # ---------- building ----------
    def insert(self, word: str, weight: float = 1.0):
        if not isinstance(word, str) or not word:
            raise ValueError("words must be non-empty strings")
        if weight < 0:
            raise ValueError("weights must be non-negative")
        node = self.root
        path = [node]
        for char in word:
            child = node.children.get(char)
            if child is None:
                child = _Node()
                node.children[char] = child
                self.nodes += 1
            node = child
            path.append(node)
        if not node.is_word:
            self.words += 1
        node.is_word = True
        node.weight = weight
        for ancestor in path:
            if weight > ancestor.best:
                ancestor.best = weight

    def build(self, pairs):
        """pairs: iterable of (word, weight)."""
        for word, weight in pairs:
            self.insert(word, weight)
        return self

    # ---------- lookup ----------
    def _walk(self, prefix: str) -> _Node | None:
        node = self.root
        for char in prefix:
            node = node.children.get(char)
            if node is None:
                return None
        return node

    def __contains__(self, word: str) -> bool:
        node = self._walk(word)
        return bool(node and node.is_word)

    def weight(self, word: str) -> float:
        node = self._walk(word)
        if not node or not node.is_word:
            raise KeyError(word)
        return node.weight

    def count_prefix(self, prefix: str) -> int:
        """How many stored words start with prefix."""
        node = self._walk(prefix)
        if node is None:
            return 0
        stack = [node]
        total = 0
        while stack:
            current = stack.pop()
            if current.is_word:
                total += 1
            stack.extend(current.children.values())
        return total

    def completions(self, prefix: str, k: int = 5):
        """Top k (word, weight) pairs for the prefix, heaviest first."""
        if k < 1:
            raise ValueError("k must be at least 1")
        node = self._walk(prefix)
        if node is None:
            return []
        results: list[tuple[float, str]] = []
        stack = [(node, prefix)]
        while stack:
            current, text = stack.pop()
            if current.is_word:
                if len(results) < k:
                    heapq.heappush(results, (current.weight, text))
                elif current.weight > results[0][0]:
                    heapq.heapreplace(results, (current.weight, text))
            for char, child in current.children.items():
                if len(results) >= k and child.best <= results[0][0]:
                    continue                     # nothing under here can make the top k
                stack.append((child, text + char))
        return sorted(((text, weight) for weight, text in results), key=lambda item: (-item[1], item[0]))

    def longest_prefix(self, text: str) -> str:
        """Longest stored word that is a prefix of text."""
        node = self.root
        best_length = 0
        for position, char in enumerate(text, start=1):
            node = node.children.get(char)
            if node is None:
                break
            if node.is_word:
                best_length = position
        return text[:best_length]

    def __len__(self):
        return self.words

    def __repr__(self):
        return f"Trie(words={self.words}, nodes={self.nodes})"
