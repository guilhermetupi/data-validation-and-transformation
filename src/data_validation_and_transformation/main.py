from data_validation_and_transformation.args_parse import args_parse
from data_validation_and_transformation.fetch_posts import fetch_posts
from data_validation_and_transformation.filter_posts import filter_posts
from data_validation_and_transformation.write_csv import write_csv


def main():
    print("Welcome to Data Validation and Transformation CLI!")
    print("Starting to fetch some data...")


    posts = fetch_posts()
    filtered_posts = filter_posts(posts)

    [output_path, max_items] = args_parse()

    limited_posts = filtered_posts
    if max_items:
        limited_posts = limited_posts[:max_items]

    write_csv(output_path, limited_posts)
    print("Some data fetched successfully!")



if __name__ == "__main__":
    main()