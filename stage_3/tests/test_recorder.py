from recorder import record_reservation, SHARED_TOKEN

def test_valid_token_writes_file(tmp_path, monkeypatch):
    monkeypatch.setattr("recorder.RESERVATION_FILE", tmp_path / "out.txt")
    monkeypatch.setattr("recorder.LOCK_FILE", tmp_path / "out.lock")
    result = record_reservation("Anna", "ABC123", "10-12", SHARED_TOKEN)
    assert "Recorded" in result

def test_wrong_token_is_rejected():
    result = record_reservation("Anna", "ABC123", "10-12", "wrong")
    assert result == "Unauthorized"