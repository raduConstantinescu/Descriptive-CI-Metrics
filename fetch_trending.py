"""Fetch trending GitHub repositories and write them to repos.txt.

Uses GitHub's search API to find repositories created in the last N days,
sorted by stars — a reliable proxy for "trending".

Usage:
    python fetch_trending.py [--days 7] [--count 25] [--language python] [--output repos.txt]
"""
import argparse
import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from github import Github


def fetch_trending_repos(access_token, days=7, count=25, language=None):
    """Return a list of 'owner/repo' strings for top-starred repos created in the last `days` days."""
    g = Github(access_token)

    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    query = f"created:>{since} stars:>10"
    if language:
        query += f" language:{language}"

    results = g.search_repositories(query=query, sort="stars", order="desc")

    repos = []
    for repo in results[:count]:
        repos.append(repo.full_name)

    print(f"Fetched {len(repos)} trending repos (created in last {days} days, sorted by stars)")
    return repos


def write_repos(repos, output_file):
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("\n".join(repos) + "\n")
    print(f"Written to {output_file}")


if __name__ == "__main__":
    load_dotenv()

    parser = argparse.ArgumentParser(description="Fetch trending GitHub repos into repos.txt")
    parser.add_argument("--days", type=int, default=7, help="Repos created in the last N days (default: 7)")
    parser.add_argument("--count", type=int, default=25, help="Number of repos to fetch (default: 25)")
    parser.add_argument("--language", type=str, default=None, help="Filter by programming language (e.g. python)")
    parser.add_argument("--output", type=str, default="repos.txt", help="Output file (default: repos.txt)")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_ACCESS_TOKEN")
    if not token:
        raise EnvironmentError("GITHUB_ACCESS_TOKEN not set in environment or .env file")

    repos = fetch_trending_repos(
        access_token=token,
        days=args.days,
        count=args.count,
        language=args.language,
    )
    write_repos(repos, args.output)
