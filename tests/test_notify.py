from app.notify import run_hook


def test_run_hook_returns_output():
    assert run_hook("echo done").strip() == "done"
