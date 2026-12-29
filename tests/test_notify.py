from app.notify import run_hook


def test_run_hook_returns_output():
    assert run_hook("echo done").strip() == "done"


def test_run_hook_treats_shell_characters_as_text(tmp_path):
    marker = tmp_path / "pwned"
    output = run_hook(f"echo hi; touch {marker}")
    assert not marker.exists()
    assert output.strip() == f"hi; touch {marker}"
