import pytest

from trie import Trie


def sample():
    return Trie().build([
        ("apple", 5), ("application", 9), ("apply", 3), ("appetite", 1),
        ("banana", 4), ("band", 2), ("bandana", 7),
    ])


def test_insert_and_membership():
    trie = sample()
    assert "apple" in trie
    assert "appl" not in trie
    assert len(trie) == 7
    assert trie.weight("application") == 9
    with pytest.raises(KeyError):
        trie.weight("missing")


def test_prefix_counts():
    trie = sample()
    assert trie.count_prefix("app") == 4
    assert trie.count_prefix("ban") == 3
    assert trie.count_prefix("zzz") == 0


def test_completions_are_ordered_by_weight():
    trie = sample()
    top = trie.completions("app", k=3)
    assert [word for word, _ in top] == ["application", "apple", "apply"]
    assert top[0][1] == 9


def test_completions_respect_k_and_missing_prefix():
    trie = sample()
    assert len(trie.completions("ban", k=2)) == 2
    assert trie.completions("x", k=5) == []
    with pytest.raises(ValueError):
        trie.completions("app", k=0)


def test_reinsert_updates_weight_without_duplicating():
    trie = Trie()
    trie.insert("word", 1)
    trie.insert("word", 10)
    assert len(trie) == 1
    assert trie.weight("word") == 10


def test_longest_prefix():
    trie = sample()
    assert trie.longest_prefix("applications") == "application"
    assert trie.longest_prefix("appletree") == "apple"
    assert trie.longest_prefix("zebra") == ""


def test_node_count_is_shared_prefix_aware():
    trie = Trie()
    trie.insert("aaaa")
    trie.insert("aaab")
    # root + a + a + a + a + b = 6 nodes for two words that share three characters
    assert trie.nodes == 6


def test_validation():
    trie = Trie()
    with pytest.raises(ValueError):
        trie.insert("")
    with pytest.raises(ValueError):
        trie.insert("ok", -1)
    with pytest.raises(ValueError):
        trie.insert(None)
