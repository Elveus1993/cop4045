"""Flask comment board application for Problem 5."""

import csv
from datetime import datetime
from pathlib import Path

from flask import Flask, redirect, render_template, request, session, url_for


app = Flask(__name__)
app.config["SECRET_KEY"] = "p5-comment-board-session-key"

COMMENTS_FILE = Path(__file__).with_name("comments.csv")
CSV_FIELDS = ["author", "timestamp", "hashtags", "comment text"]


def _ensure_comments_file():
    """Create the comments CSV and header if they do not exist.

    Args:
        None.

    Returns:
        None.

    Raises:
        OSError: If the comments file cannot be opened.
        csv.Error: If the CSV header cannot be written.
    """
    try:
        with COMMENTS_FILE.open(
                "a+", newline="", encoding="utf-8") as comments_file:
            comments_file.seek(0)
            first_row = next(csv.reader(comments_file), None)
            if not first_row:
                comments_file.seek(0, 2)
                csv.writer(comments_file).writerow(CSV_FIELDS)
    except (OSError, csv.Error) as error:
        print(f"Could not initialize the comments file: {error}")
        raise


def _load_comments():
    """Read comments from the CSV file in stored order.

    Args:
        None.

    Returns:
        A list of comment dictionaries.

    Raises:
        OSError: If the comments file cannot be read.
        csv.Error: If the comments CSV cannot be parsed.
    """
    _ensure_comments_file()
    try:
        with COMMENTS_FILE.open(
                "r", newline="", encoding="utf-8") as comments_file:
            return list(csv.DictReader(comments_file))
    except (OSError, csv.Error) as error:
        print(f"Could not read recent comments: {error}")
        raise


def _save_comment(author, hashtags, comment):
    """Append a comment and its metadata to the CSV file.

    Args:
        author: The name of the comment's author.
        hashtags: Hashtags submitted with the comment.
        comment: The comment text.

    Returns:
        None.

    Raises:
        OSError: If the comments file cannot be written.
        csv.Error: If the comment row cannot be encoded as CSV.
    """
    _ensure_comments_file()
    now = datetime.now()
    timestamp = now.strftime("%m/%d/%Y %I:%M%p")
    date, time = timestamp.split(" ", 1)
    timestamp = f"{date} {int(time[:2])}{time[2:]}"

    try:
        with COMMENTS_FILE.open(
                "a", newline="", encoding="utf-8") as comments_file:
            csv.writer(comments_file).writerow(
                [author, timestamp, hashtags, comment])
    except (OSError, csv.Error) as error:
        print(f"Could not save your comment: {error}")
        raise


def _filter_comments(comments, query, author):
    """Return comments matching all search terms and optional author.

    Args:
        comments: Comment dictionaries loaded from the CSV file.
        query: Search text whose whitespace-separated terms must match.
        author: Optional author name to match case-insensitively.

    Returns:
        Matching comments in their original order.

    Raises:
        None.
    """
    terms = query.casefold().split()
    expected_author = author.casefold()
    matching_comments = []

    for comment in comments:
        searchable_text = (
            f"{comment['comment text']} {comment['hashtags']}".casefold()
        )
        if expected_author and (
                comment["author"].casefold() != expected_author):
            continue
        if all(term in searchable_text for term in terms):
            matching_comments.append(comment)

    return matching_comments


@app.route("/", methods=["GET", "POST"])
def index():
    """Display recent comments or save a submitted comment.

    Args:
        None.

    Returns:
        A rendered comment board or a redirect after form submission.

    Raises:
        OSError: If comments cannot be read from or written to the CSV.
        csv.Error: If the comments CSV cannot be parsed or written.
    """
    if request.method == "POST":
        author = request.form.get("user_name", "").strip()
        hashtags = request.form.get("hashtags", "").strip()
        comment = request.form.get("comment", "")
        session["user_name"] = author

        if author and comment.strip():
            _save_comment(author, hashtags, comment)
        return redirect(url_for("index"))

    comments = list(reversed(_load_comments()))
    return render_template(
        "index.html",
        comments=comments,
        empty_message="No comments yet.",
        user_name=session.get("user_name", ""),
    )


@app.route("/search", methods=["GET"])
def search():
    """Display comments matching the submitted search fields.

    Args:
        None.

    Returns:
        A rendered search results page.

    Raises:
        OSError: If comments cannot be read from the CSV.
        csv.Error: If the comments CSV cannot be parsed.
    """
    query = request.args.get("q", "").strip()
    author = request.args.get("author", "").strip()
    comments = _filter_comments(_load_comments(), query, author)
    return render_template(
        "search.html",
        comments=list(reversed(comments)),
        empty_message="No matching comments.",
        q=query,
        author=author,
    )


def main():
    """Run the Flask development server.

    Args:
        None.

    Returns:
        None.

    Raises:
        OSError: If the server cannot be started.
    """
    app.run()


if __name__ == "__main__":
    main()
