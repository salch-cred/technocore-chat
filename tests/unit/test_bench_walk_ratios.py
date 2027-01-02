from bench import dir_walk


def test_readdir_speedup_uses_same_baseline_as_stat_rows(monkeypatch, capsys):
    def timing(work, root, **kwargs):
        if work is dir_walk.path_stat:
            return 8.0
        if work is dir_walk.readdir_only:
            return 2.0
        return 4.0

    monkeypatch.setattr(dir_walk, "build", lambda root: None)
    monkeypatch.setattr(dir_walk, "per_file_us", timing)
    monkeypatch.setattr(dir_walk, "per_call_us", lambda work: 1.0)
    dir_walk.main()
    output = " ".join(capsys.readouterr().out.split())
    assert "readdir only (floor) 2.00 us/file 4.00x" in output
    assert "e.stat() 4.00 us/file 2.00x" in output
    assert "readdir floor is 25%" in output
