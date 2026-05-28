import sys
from pathlib import Path

import pytest

from data_validation_and_transformation.args_parse import args_parse


class TestArgsParse:
    """Tests for the args_parse function."""

    def test_default_values(self):
        """Default --output is ./posts.csv and --max-items is None."""
        test_argv = ["prog"]
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", test_argv)
            result = args_parse()

        assert len(result) == 2
        assert result[0] == Path("./posts.csv")
        assert result[1] is None

    def test_custom_output(self):
        """Custom --output flag is reflected in the returned path."""
        test_argv = ["prog", "--output", "/tmp/out.csv"]
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", test_argv)
            result = args_parse()

        assert result[0] == Path("/tmp/out.csv")
        assert result[1] is None

    def test_custom_max_items(self):
        """Custom --max-items flag is reflected in the returned value."""
        test_argv = ["prog", "--max-items", "42"]
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", test_argv)
            result = args_parse()

        assert result[0] == Path("./posts.csv")
        assert result[1] == 42

    def test_both_flags(self):
        """Both --output and --max-items are honoured together."""
        test_argv = ["prog", "--output", "/custom/path.csv", "--max-items", "10"]
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", test_argv)
            result = args_parse()

        assert result[0] == Path("/custom/path.csv")
        assert result[1] == 10
