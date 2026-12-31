import pytest

from docsure.cli import main


@pytest.mark.parametrize("name", ["missing.png", "broken.png"])
def test_unreadable_image_gives_a_message(tmp_path, name):
    (tmp_path / "broken.png").write_text("not an image")
    with pytest.raises(SystemExit, match="cannot read"):
        main(["extract", str(tmp_path / name)])
