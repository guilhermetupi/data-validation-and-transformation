import argparse
from pathlib import Path

def args_parse():
    parser = argparse.ArgumentParser(description="Data Validation and Transformation CLI")

    parser.add_argument("--output", type=str, default='./posts.csv', help="Output path")
    parser.add_argument("--max-items", type=int, help="Max number of items")

    args = parser.parse_args()
    output_path = Path(args.output)
    max_items = args.max_items

    return [output_path, max_items]