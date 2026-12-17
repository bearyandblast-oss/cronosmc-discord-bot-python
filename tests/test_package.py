def test_package_metadata_exists():
    import pathlib

    assert pathlib.Path("pyproject.toml").is_file()
