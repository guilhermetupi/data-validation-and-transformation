import pytest
from pydantic import ValidationError
from data_validation_and_transformation.post import Post
from data_validation_and_transformation.filter_posts import filter_posts, validate_post


class TestValidatePost:
    """Tests for the validate_post function."""

    def test_valid_dict_returns_post(self):
        """A valid post dict should return a Post instance."""
        data = {"userId": 1, "id": 1, "title": "Test Title", "body": "Test body."}
        result = validate_post(data)
        assert isinstance(result, Post)
        assert result.userId == 1
        assert result.id == 1
        assert result.title == "Test Title"
        assert result.body == "Test body."

    def test_invalid_dict_raises_validation_error(self):
        """An invalid post dict should raise a ValidationError."""
        data = {"userId": -1, "id": 1, "title": "Bad", "body": "Negative userId."}
        with pytest.raises(ValidationError):
            validate_post(data)


class TestFilterPosts:
    """Tests for the filter_posts function."""

    def test_empty_list_returns_empty_list(self):
        """Empty list should return an empty list."""
        result = filter_posts([])
        assert result == []

    def test_none_returns_empty_list(self):
        """None input should return an empty list."""
        result = filter_posts(None)
        assert result == []

    def test_all_valid_posts_returns_post_objects(self):
        """List of all valid posts returns a list of Post objects."""
        posts = [
            {"userId": 1, "id": 1, "title": "First Post", "body": "Content of the first post."},
            {"userId": 2, "id": 2, "title": "Second Post", "body": "Content of the second post."},
            {"userId": 3, "id": 3, "title": "Third Post", "body": "Content of the third post."},
        ]
        result = filter_posts(posts)

        assert len(result) == 3
        assert all(isinstance(p, Post) for p in result)
        assert result[0].title == "First Post"
        assert result[1].userId == 2
        assert result[2].body == "Content of the third post."

    def test_mixed_valid_and_invalid_posts_returns_only_valid(self):
        """Mixed valid and invalid posts returns only the valid ones.

        Invalid posts are silently skipped due to the try/finally/pass pattern
        in filter_posts.
        """
        posts = [
            {"userId": 1, "id": 1, "title": "Valid Post", "body": "Good body content."},
            {"userId": -1, "id": 2, "title": "Invalid Post", "body": "Bad userId."},
            {"userId": 3, "id": 3, "title": "Another Valid", "body": "More good content."},
            {"userId": 5, "id": -1, "title": "Bad Id", "body": "Negative id field."},
            {"userId": "not-a-number", "id": 6, "title": "Wrong Type", "body": "userId is a string."},
            {"id": 7, "title": "Missing userId", "body": "userId key is absent."},
            {"userId": 8, "id": 8, "title": "Last Valid", "body": "Final good post."},
        ]
        result = filter_posts(posts)

        assert len(result) == 3
        assert all(isinstance(p, Post) for p in result)

        titles = [p.title for p in result]
        assert "Valid Post" in titles
        assert "Another Valid" in titles
        assert "Last Valid" in titles
        assert "Invalid Post" not in titles
        assert "Bad Id" not in titles
        assert "Wrong Type" not in titles
        assert "Missing userId" not in titles

    def test_all_invalid_posts_returns_empty_list(self):
        """When every post is invalid, returns an empty list."""
        posts = [
            {"userId": -5, "id": 1, "title": "Bad", "body": "Negative userId."},
            {"userId": 0, "id": 0, "title": "Zero", "body": "All fields are zero."},
            {},
            {"userId": None, "id": 2, "title": "None", "body": "userId is None."},
        ]
        result = filter_posts(posts)
        assert result == []
