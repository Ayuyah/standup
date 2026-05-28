import subprocess
import argparse
from datetime import datetime, timedelta
from pathlib import Path

def get_yesterday():
    today = datetime.now()
    # if today is Monday, look back to Friday
    if today.weekday() == 0:
        return today - timedelta(days=3)
    return today - timedelta(days=1)

def get_git_author():
    result = subprocess.run(
        ["git", "config", "user.name"],
        capture_output=True, text=True
    )
    return result.stdout.strip()

def get_commits(repo_path, author, date):
    since = date.strftime("%Y-%m-%d 00:00:00")
    until = date.strftime("%Y-%m-%d 23:59:59")

    result = subprocess.run(
        [
            "git", "-C", str(repo_path),
            "log",
            f"--author={author}",
            f"--since={since}",
            f"--until={until}",
            "--pretty=format:%s",
            "--no-merges"
        ],
        capture_output=True, text=True
    )

    commits = result.stdout.strip().splitlines()
    return [c for c in commits if c]

def main():
    parser = argparse.ArgumentParser(description="Generate a standup log from git history")
    parser.add_argument("--repos",  nargs="+", help="Paths to repos (default: current folder)", default=["."])
    parser.add_argument("--author", help="Git author name (default: your git config name)")
    parser.add_argument("--date",   help="Date to check (YYYY-MM-DD). Default: yesterday")
    args = parser.parse_args()

    author = args.author or get_git_author()

    if args.date:
        date = datetime.strptime(args.date, "%Y-%m-%d")
    else:
        date = get_yesterday()

    print(f"\nStandup — {date.strftime('%A %d %B %Y')}")
    print(f"Author  — {author}\n")

    total = 0

    for repo in args.repos:
        repo_path = Path(repo).resolve()

        if not (repo_path / ".git").exists():
            print(f"  skipping {repo_path.name} — not a git repo\n")
            continue

        commits = get_commits(repo_path, author, date)

        if not commits:
            print(f"  {repo_path.name}: no commits\n")
            continue

        print(f"  project: {repo_path.name}")
        for commit in commits:
            print(f"  • {commit}")
        print()
        total += len(commits)

    if total == 0:
        print("No commits found for that day.")
    else:
        print(f"Total: {total} commit(s)\n")

if __name__ == "__main__":
    main()
