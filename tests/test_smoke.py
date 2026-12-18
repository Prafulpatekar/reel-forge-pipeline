import pipeline


def test_package_has_version() -> None:
    assert pipeline.__version__ == "0.1.0"
