from src.utils.output_manager import OutputManager


def test_slugify_normalizes_name() -> None:
    assert OutputManager.slugify("ACME Labs, Inc.") == "acme-labs-inc"
