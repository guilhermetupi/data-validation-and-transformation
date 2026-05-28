import sys

import httpx


def fetch_posts():
    try:
        response = httpx.get('https://jsonplaceholder.typicode.com/posts')

        content_type = response.headers.get("content-type", "")

        if response.status_code != 200:
            if "text/html" in content_type:
                print(
                    f"Error: API returned HTML instead of JSON "
                    f"(status {response.status_code})"
                )
            else:
                print(
                    f"Error: API request failed with status {response.status_code}"
                )
                print(f"Response: {response.text[:300]}")
            sys.exit(1)

        if "application/json" not in content_type:
            print(
                f"Error: unexpected content type '{content_type}', "
                f"expected JSON (status {response.status_code})"
            )
            sys.exit(1)

        posts = response.json()

        if isinstance(posts, list):
            return posts
        else:
            print(f"Error: expected a list but got {type(posts).__name__}")
            sys.exit(1)

    except httpx.HTTPError as e:
        print(f"HTTP request failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)
