from bench import shard


def test_distribution_includes_unoccupied_buckets(monkeypatch, capsys):
    # Half the buckets get two rooms apiece instead of one; the rest get none.
    monkeypatch.setattr(shard, "ROOMS", 256)
    monkeypatch.setattr(shard.store, "_shard", lambda name: f"{int(name[-6:]) // 2:02x}")
    shard.distribution()
    output = " ".join(capsys.readouterr().out.split())
    assert "buckets occupied 128 / 256" in output
    assert "mean / min / max load 1.0 / 0 / 2" in output
    assert "chi-square / df (1.00 is uniform) 1.00" in output
