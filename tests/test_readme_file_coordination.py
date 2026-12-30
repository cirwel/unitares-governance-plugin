"""Keep the install page usable with servers that predate advisory claims."""

from pathlib import Path


def test_file_coordination_distinguishes_server_tools_and_client_hooks():
    readme = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
    overview = " ".join(readme.split("## Install", 1)[0].split())
    assert "If the server lists `file_claim`" in overview
    assert "Claims are advisory" in overview
    assert "[optional hooks](#what-runs-automatically)" in overview
    assert "#file-claims-and-edit-leases" in overview
