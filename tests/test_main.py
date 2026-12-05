"""CLI entry points: --smoke and --version must stay available to CI."""


def test_smoke_flag_is_parsed():
    from virtdeck.main import _parse_args

    assert _parse_args(["--smoke"]).smoke is True
    assert _parse_args([]).smoke is False


def test_version_flag_is_parsed():
    from virtdeck.main import _parse_args

    assert _parse_args(["--version"]).version is True
