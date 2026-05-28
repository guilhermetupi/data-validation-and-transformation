"""Tests for the Post Pydantic model."""

import pytest
from pydantic import ValidationError
from data_validation_and_transformation.post import Post


class TestPostValidCreation:
    """Tests that valid Post instances can be created."""

    def test_valid_post_with_minimum_values(self):
        """A Post with the minimum valid values (userId=1, id=1) should be created successfully."""
        post = Post(userId=1, id=1, title="Test", body="Body")
        assert post.userId == 1
        assert post.id == 1
        assert post.title == "Test"
        assert post.body == "Body"

    def test_valid_post_with_large_values(self):
        """A Post with large positive integers should be created successfully."""
        post = Post(userId=999999, id=888888, title="Large Title", body="Large body")
        assert post.userId == 999999
        assert post.id == 888888

    def test_valid_post_with_empty_string_fields(self):
        """title and body can be empty strings."""
        post = Post(userId=1, id=1, title="", body="")
        assert post.title == ""
        assert post.body == ""

    def test_valid_post_with_special_characters(self):
        """title and body can contain special characters."""
        post = Post(
            userId=5,
            id=10,
            title="Hello, World! @#$%",
            body="Line 1\nLine 2\tTabbed",
        )
        assert post.title == "Hello, World! @#$%"
        assert post.body == "Line 1\nLine 2\tTabbed"

    def test_valid_post_with_unicode(self):
        """title and body can contain unicode characters."""
        post = Post(
            userId=42, id=7, title="Título com acentos", body="Corpo também áéíóú"
        )
        assert post.title == "Título com acentos"
        assert post.body == "Corpo também áéíóú"


class TestPostUserIdValidation:
    """Tests for the userId field (must be > 0)."""

    def test_user_id_zero_raises_error(self):
        """userId=0 should raise ValidationError because Field(gt=0) requires > 0."""
        with pytest.raises(ValidationError):
            Post(userId=0, id=1, title="Title", body="Body")

    def test_user_id_negative_raises_error(self):
        """A negative userId should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=-1, id=1, title="Title", body="Body")

    def test_user_id_very_negative_raises_error(self):
        """A very negative userId should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=-100, id=1, title="Title", body="Body")


class TestPostIdValidation:
    """Tests for the id field (must be > 0)."""

    def test_id_zero_raises_error(self):
        """id=0 should raise ValidationError because Field(gt=0) requires > 0."""
        with pytest.raises(ValidationError):
            Post(userId=1, id=0, title="Title", body="Body")

    def test_id_negative_raises_error(self):
        """A negative id should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=1, id=-1, title="Title", body="Body")

    def test_id_very_negative_raises_error(self):
        """A very negative id should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=1, id=-50, title="Title", body="Body")


class TestPostMissingFields:
    """Tests that omitting each required field raises ValidationError."""

    def test_missing_user_id_raises_error(self):
        """Omitting userId should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(id=1, title="Title", body="Body")

    def test_missing_id_raises_error(self):
        """Omitting id should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=1, title="Title", body="Body")

    def test_missing_title_raises_error(self):
        """Omitting title should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=1, id=1, body="Body")

    def test_missing_body_raises_error(self):
        """Omitting body should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=1, id=1, title="Title")

    def test_all_fields_missing_raises_error(self):
        """Omitting all fields should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post()

    def test_empty_kwargs_raises_error(self):
        """Passing no arguments should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(**{})


class TestPostModelValidate:
    """Tests for the model_validate() class method."""

    def test_model_validate_with_valid_dict(self):
        """model_validate() should return a Post from a valid dict."""
        post = Post.model_validate({"userId": 1, "id": 1, "title": "T", "body": "B"})
        assert isinstance(post, Post)
        assert post.userId == 1
        assert post.id == 1
        assert post.title == "T"
        assert post.body == "B"

    def test_model_validate_with_invalid_user_id(self):
        """model_validate() should raise ValidationError when userId is invalid."""
        with pytest.raises(ValidationError):
            Post.model_validate({"userId": 0, "id": 1, "title": "T", "body": "B"})

    def test_model_validate_with_missing_field(self):
        """model_validate() should raise ValidationError when a required field is missing."""
        with pytest.raises(ValidationError):
            Post.model_validate({"userId": 1, "id": 1, "title": "T"})

    def test_model_validate_with_extra_fields(self):
        """model_validate() should accept extra fields (by default Pydantic ignores them)."""
        post = Post.model_validate(
            {"userId": 2, "id": 3, "title": "T", "body": "B", "extra": "ignored"}
        )
        assert post.userId == 2
        assert post.id == 3


class TestPostModelDump:
    """Tests for the model_dump() instance method."""

    def test_model_dump_returns_correct_dict(self):
        """model_dump() should return a dict with all fields."""
        post = Post(userId=1, id=2, title="Hello", body="World")
        data = post.model_dump()
        assert data == {"userId": 1, "id": 2, "title": "Hello", "body": "World"}

    def test_model_dump_round_trip(self):
        """Dumping and validating again should produce an equivalent Post."""
        original = Post(userId=10, id=20, title="Round", body="Trip")
        data = original.model_dump()
        restored = Post.model_validate(data)
        assert restored == original


class TestPostFieldTypeEnforcement:
    """Tests that Pydantic enforces field types."""

    def test_string_for_user_id_raises_error(self):
        """Passing a string for userId should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId="not-an-int", id=1, title="Title", body="Body")

    def test_float_for_user_id_raises_error(self):
        """Passing a float for userId should raise ValidationError (strict mode)."""
        with pytest.raises(ValidationError):
            Post(userId=1.5, id=1, title="Title", body="Body")

    def test_string_for_id_raises_error(self):
        """Passing a string for id should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=1, id="not-an-int", title="Title", body="Body")

    def test_float_for_id_raises_error(self):
        """Passing a float for id should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=1, id=3.14, title="Title", body="Body")

    def test_int_for_title_raises_error(self):
        """Passing an int for title should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=1, id=1, title=123, body="Body")

    def test_int_for_body_raises_error(self):
        """Passing an int for body should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=1, id=1, title="Title", body=456)

    def test_none_for_user_id_raises_error(self):
        """Passing None for userId should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=None, id=1, title="Title", body="Body")

    def test_dict_for_title_raises_error(self):
        """Passing a dict for title should raise ValidationError."""
        with pytest.raises(ValidationError):
            Post(userId=1, id=1, title={"key": "value"}, body="Body")


class TestPostEquality:
    """Tests for Post equality behavior."""

    def test_two_identical_posts_are_equal(self):
        """Posts with the same field values should be equal."""
        post_a = Post(userId=1, id=1, title="Same", body="Same")
        post_b = Post(userId=1, id=1, title="Same", body="Same")
        assert post_a == post_b

    def test_two_different_posts_are_not_equal(self):
        """Posts with different field values should not be equal."""
        post_a = Post(userId=1, id=1, title="A", body="A")
        post_b = Post(userId=1, id=1, title="B", body="B")
        assert post_a != post_b


class TestPostRepr:
    """Tests for the Post string representation."""

    def test_repr_contains_class_name(self):
        """__repr__ should contain 'Post'."""
        post = Post(userId=1, id=1, title="T", body="B")
        assert "Post" in repr(post)

    def test_str_contains_fields(self):
        """__str__ should contain field values."""
        post = Post(userId=5, id=10, title="My Title", body="My Body")
        representation = str(post)
        assert "5" in representation
        assert "10" in representation
        assert "My Title" in representation
        assert "My Body" in representation
