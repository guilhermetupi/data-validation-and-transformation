import csv
from pathlib import Path

from data_validation_and_transformation.post import Post
from data_validation_and_transformation.write_csv import write_csv


class TestWriteCsv:
    """Tests for the write_csv function."""

    def test_writes_csv_with_correct_headers_and_data(self, tmp_path):
        """Writes a CSV file with correct headers and data rows."""
        output_path = tmp_path / "output.csv"
        posts = [
            Post(userId=1, id=10, title="First Title", body="First body content."),
            Post(userId=2, id=20, title="Second Title", body="Second body content."),
        ]

        write_csv(output_path, posts)

        assert output_path.exists()

        with output_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        assert len(rows) == 2
        assert rows[0] == {
            "userId": "1",
            "id": "10",
            "title": "First Title",
            "body": "First body content.",
        }
        assert rows[1] == {
            "userId": "2",
            "id": "20",
            "title": "Second Title",
            "body": "Second body content.",
        }

    def test_creates_parent_directories(self, tmp_path):
        """Creates parent directories that do not yet exist."""
        output_path = tmp_path / "a" / "b" / "c" / "nested_output.csv"
        posts = [
            Post(userId=1, id=1, title="Nested Post", body="Written into a nested path."),
        ]

        write_csv(output_path, posts)

        assert output_path.exists()
        assert output_path.parent.is_dir()

    def test_handles_empty_list(self, tmp_path):
        """An empty data list writes only the header row."""
        output_path = tmp_path / "empty.csv"

        write_csv(output_path, [])

        assert output_path.exists()

        with output_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        # Only the header was written; there are zero data rows.
        assert len(rows) == 0

    def test_csv_content_is_correct(self, tmp_path):
        """Read back the raw CSV content and verify headers and data."""
        output_path = tmp_path / "content_check.csv"
        posts = [
            Post(userId=42, id=99, title="Check Title", body="Check body."),
        ]

        write_csv(output_path, posts)

        with output_path.open("r", encoding="utf-8") as f:
            content = f.read()

        # The header row must appear.
        assert "userId,id,title,body" in content

        # The data row must appear; values are strings in the CSV.
        assert "42,99,Check Title,Check body." in content

        # Ensure there are exactly two lines (header + one data row).
        lines = [line for line in content.splitlines() if line.strip()]
        assert len(lines) == 2
