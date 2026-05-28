import csv
from pathlib import Path
from typing import List

from data_validation_and_transformation.post import Post


def write_csv(output_path: Path, data: List[Post]):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open(mode='w', newline='', encoding='utf-8') as output_file:
        writer = csv.DictWriter(output_file, ['userId', 'id', 'title', 'body'])
        writer.writeheader()
        writer.writerows(post.model_dump() for post in data)