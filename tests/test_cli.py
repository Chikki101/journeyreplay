import pytest

from journeyreplay.cli import main


@pytest.mark.parametrize("option", ["--interval", "--duration"])
@pytest.mark.parametrize("value", ["0", "-1", "nan", "inf"])
def test_rejects_invalid_times(tmp_path, capsys, option, value):
    with pytest.raises(SystemExit):
        main(["record", str(tmp_path / "ride.jsonl"), option, value])
    assert "greater than 0" in capsys.readouterr().err