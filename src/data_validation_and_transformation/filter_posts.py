from typing import List, Any

from pydantic import ValidationError

from data_validation_and_transformation.post import Post


def filter_posts(posts: List[Any]) -> List[Post]:
    if posts is None or len(posts) == 0:
        return []
    filtered_posts = []
    for post in posts:
        try:
            filtered_posts.append(Post.model_validate(post))
        except ValidationError:
            pass
    return filtered_posts