from typing import List, Any

from pydantic import ValidationError

from data_validation_and_transformation.post import Post


def validate_post(post: dict) -> Post:
    """Validate a single post dict and return a Post instance.

    Args:
        post: A dictionary representing a post.

    Returns:
        A validated Post instance.

    Raises:
        ValidationError: If the post dict is invalid.
    """
    return Post.model_validate(post)


def filter_posts(posts: List[Any]) -> List[Post]:
    if posts is None or len(posts) == 0:
        return []
    filtered_posts = []
    for post in posts:
        try:
            filtered_posts.append(validate_post(post))
        except ValidationError:
            pass
    return filtered_posts
