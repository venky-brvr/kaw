import os
import unittest


def setup_suite() -> None:
    """Set all neccessary environment variables before invoking any tests.

    This is required so that the configuration classes can find the example.* files.
    """
    os.environ["AUTH_CONTEXT"] = "./tests/example.auth.context.yaml"
    os.environ["SETTINGS_CONFIG"] = "./tests/example.settings.yaml"


if __name__ == "__main__":
    setup_suite()
    this_dir = os.path.dirname(__file__)
    parent_dir = os.path.dirname(this_dir)
    loader = unittest.TestLoader()
    tests = loader.discover(
        start_dir=this_dir,
        pattern="test_*.py",
        top_level_dir=parent_dir,
    )
    runner = unittest.TextTestRunner()
    runner.run(tests)
