from unittest.mock import patch

import httpx
import pytest

from data_validation_and_transformation.fetch_posts import fetch_posts


class TestFetchPosts:
    """Tests for the fetch_posts function."""

    @patch("data_validation_and_transformation.fetch_posts.httpx.get")
    def test_successful_fetch_returns_list(self, mock_get):
        """A valid HTTP response with a JSON list returns that list."""
        fake_posts = [
            {"id": 1, "title": "Post 1"},
            {"id": 2, "title": "Post 2"},
        ]
        mock_response = httpx.Response(status_code=200, json=fake_posts)
        mock_get.return_value = mock_response

        result = fetch_posts()

        assert result == fake_posts
        mock_get.assert_called_once_with(
            "https://jsonplaceholder.typicode.com/posts"
        )

    @patch("data_validation_and_transformation.fetch_posts.httpx.get")
    def test_non_list_response_exits(self, mock_get):
        """When json() returns a non-list, sys.exit(1) is raised."""
        mock_response = httpx.Response(status_code=200, json={"not": "a list"})
        mock_get.return_value = mock_response

        with pytest.raises(SystemExit) as exc_info:
            fetch_posts()

        assert exc_info.value.code == 1

    @patch("data_validation_and_transformation.fetch_posts.httpx.get")
    def test_http_error_exits(self, mock_get):
        """When httpx.get raises, sys.exit(1) is raised."""
        mock_get.side_effect = httpx.RequestError("Connection failed")

        with pytest.raises(SystemExit) as exc_info:
            fetch_posts()

        assert exc_info.value.code == 1
