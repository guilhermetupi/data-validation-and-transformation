"""Integration tests for the full fetch -> filter -> export pipeline.

Uses pytest-httpserver to provide a local HTTP server and patches
fetch_posts' httpx.get call so requests are redirected there.
"""

import csv
from pathlib import Path
from unittest.mock import patch

import httpx
import pytest

from data_validation_and_transformation.fetch_posts import fetch_posts
from data_validation_and_transformation.filter_posts import filter_posts
from data_validation_and_transformation.write_csv import write_csv


class TestIntegration:
    """Integration tests exercising the complete data pipeline."""

    # ------------------------------------------------------------------
    # Helper
    # ------------------------------------------------------------------

    @staticmethod
    def _read_csv(output_path: Path) -> list[dict[str, str]]:
        """Return all rows from *output_path* as a list of dicts."""
        with output_path.open(newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    # ------------------------------------------------------------------
    # Tests
    # ------------------------------------------------------------------

    def test_happy_path_serves_csv_with_all_posts(
        self, httpserver, tmp_path
    ):
        """Full pipeline: valid JSON from server produces correct CSV."""
        # Arrange -- test data
        expected = [
            {"userId": "1", "id": "1", "title": "delectus aut", "body": "quia..."},
            {
                "userId": "2",
                "id": "2",
                "title": "qui est esse",
                "body": "est rerum tempore",
            },
        ]
        raw_posts = [
            {"userId": 1, "id": 1, "title": "delectus aut", "body": "quia..."},
            {
                "userId": 2,
                "id": 2,
                "title": "qui est esse",
                "body": "est rerum tempore",
            },
        ]

        httpserver.expect_request("/posts").respond_with_json(raw_posts)

        output_path = tmp_path / "out.csv"

        # Act -- capture real httpx.get before patching to avoid recursion
        real_get = httpx.get

        def _redirect(url):
            return real_get(httpserver.url_for("/posts"))

        with patch(
            "data_validation_and_transformation.fetch_posts.httpx.get",
            side_effect=_redirect,
        ):
            posts_list = fetch_posts()

        validated = filter_posts(posts_list)
        write_csv(output_path, validated)

        # Assert
        rows = self._read_csv(output_path)
        assert len(rows) == 2
        assert rows == expected

    def test_html_response_exits_with_system_exit(self, httpserver):
        """When the server returns HTML, fetch_posts calls sys.exit(1)."""
        httpserver.expect_request("/posts").respond_with_data(
            "<html><body>Server Error</body></html>",
            content_type="text/html",
            status=200,
        )

        real_get = httpx.get

        def _redirect(url):
            return real_get(httpserver.url_for("/posts"))

        with patch(
            "data_validation_and_transformation.fetch_posts.httpx.get",
            side_effect=_redirect,
        ):
            with pytest.raises(SystemExit) as exc_info:
                fetch_posts()

        assert exc_info.value.code == 1

    def test_non_list_json_response_exits_with_system_exit(self, httpserver):
        """When JSON body is a dict (not list), fetch_posts exits."""
        httpserver.expect_request("/posts").respond_with_json(
            {"error": "not an array"}
        )

        real_get = httpx.get

        def _redirect(url):
            return real_get(httpserver.url_for("/posts"))

        with patch(
            "data_validation_and_transformation.fetch_posts.httpx.get",
            side_effect=_redirect,
        ):
            with pytest.raises(SystemExit) as exc_info:
                fetch_posts()

        assert exc_info.value.code == 1

    def test_mixed_valid_and_invalid_posts_filters_accordingly(
        self, httpserver, tmp_path
    ):
        """Only posts that pass Pydantic validation appear in the CSV."""
        raw_posts = [
            # Valid
            {"userId": 1, "id": 1, "title": "Good", "body": "valid post"},
            # Invalid: userId must be > 0
            {"userId": 0, "id": 2, "title": "Bad", "body": "zero user"},
            # Invalid: id must be > 0
            {"userId": 3, "id": 0, "title": "Bad", "body": "zero id"},
            # Invalid: empty dict (missing all fields)
            {},
            # Invalid: missing title and body
            {"userId": 5, "id": 4},
            # Valid
            {
                "userId": 6,
                "id": 5,
                "title": "Another Good",
                "body": "also valid",
            },
        ]

        httpserver.expect_request("/posts").respond_with_json(raw_posts)
        output_path = tmp_path / "filtered.csv"

        real_get = httpx.get

        def _redirect(url):
            return real_get(httpserver.url_for("/posts"))

        with patch(
            "data_validation_and_transformation.fetch_posts.httpx.get",
            side_effect=_redirect,
        ):
            posts_list = fetch_posts()

        validated = filter_posts(posts_list)
        write_csv(output_path, validated)

        rows = self._read_csv(output_path)
        assert len(rows) == 2
        assert rows[0] == {
            "userId": "1",
            "id": "1",
            "title": "Good",
            "body": "valid post",
        }
        assert rows[1] == {
            "userId": "6",
            "id": "5",
            "title": "Another Good",
            "body": "also valid",
        }
