from storage import Storage


def test_history_order_and_limit(tmp_path):
    s = Storage(str(tmp_path / "t.db"))
    for i in range(5):
        s.add_message(1, "user", f"m{i}")
    h = s.get_history(1, limit=3)
    assert [m["content"] for m in h] == ["m2", "m3", "m4"]


def test_users_are_isolated_and_clear(tmp_path):
    s = Storage(str(tmp_path / "t.db"))
    s.add_message(1, "user", "a")
    s.add_message(2, "user", "b")
    s.clear_history(1)
    assert s.get_history(1) == []
    assert len(s.get_history(2)) == 1


def test_prune_keeps_latest(tmp_path):
    s = Storage(str(tmp_path / "t.db"))
    for i in range(10):
        s.add_message(1, "user", f"m{i}")
    s.prune(1, keep=4)
    assert [m["content"] for m in s.get_history(1, 50)] == ["m6", "m7", "m8", "m9"]


def test_persists_across_instances(tmp_path):
    p = str(tmp_path / "t.db")
    Storage(p).add_message(7, "user", "salom")
    assert Storage(p).get_history(7)[0]["content"] == "salom"


def test_stats(tmp_path):
    s = Storage(str(tmp_path / "t.db"))
    s.add_message(1, "user", "a")
    s.add_message(2, "user", "b")
    s.add_message(2, "assistant", "c")
    assert s.stats() == {"users": 2, "messages": 3}
