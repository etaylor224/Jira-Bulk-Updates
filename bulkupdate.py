from atlassian import Jira
from requests.exceptions import HTTPError, RequestException
import logging
import argparse
import csv


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] - %(message)s",
)
logger = logging.getLogger(__name__)


def parse_keys(raw_keys):
    """Accept space and/or comma separated keys; uppercase and de-duplicate them."""
    keys = " ".join(raw_keys).replace(",", " ").upper().split()
    return list(dict.fromkeys(keys))


def read_keys_from_csv(path):
    """Read the issue keys from the 'Issue key' column of a Jira CSV export."""
    # utf-8-sig handles the invisible marker Excel adds when it re-saves a CSV
    with open(path, newline="", encoding="utf-8-sig") as f:
        header_line = f.readline()
        f.seek(0)

        # Jira lets you choose the delimiter when exporting
        delimiter = max(",;|^\t", key=header_line.count)
        reader = csv.reader(f, delimiter=delimiter)
        header = [name.strip().lower() for name in next(reader, [])]

        for name in ("issue key", "key"):
            if name in header:
                column = header.index(name)
                break
        else:
            raise ValueError("no 'Issue key' column found in the header row")

        return parse_keys(row[column] for row in reader if len(row) > column)


def dry_run(jira, issue_list, status, comment):
    """Check each issue can move to the status. Returns the keys that can't."""
    failed = []

    for issue in issue_list:
        issue_key = issue["key"]

        try:
            transition_id = jira.get_transition_id_to_status_name(issue_key, status)
        except (RequestException, ValueError) as e:
            logger.error(f"[DRY RUN] Could not check {issue_key}: {e}")
            failed.append(issue_key)
            continue

        if transition_id is None:
            logger.error(
                f"[DRY RUN] {issue_key} cannot move to status '{status}' "
                f"from its current status"
            )
            failed.append(issue_key)
            continue

        logger.info(
            f"[DRY RUN] Would update {issue_key} "
            f"to status '{status}' "
            f"with comment '{comment}'"
        )

    return failed


def update_issues(jira, issue_list, status, comment):
    """Update each issue, continuing past failures. Returns the keys that failed."""
    failed = []

    for issue in issue_list:
        issue_key = issue["key"]

        logger.info(f"Updating {issue_key}")

        try:
            jira.set_issue_status(
                issue_key=issue_key,
                status_name=status,
                update={
                    "comment": [{"add": {"body": comment}}]})
        except (RequestException, ValueError) as e:
            logger.error(f"Failed to update {issue_key}: {e}")
            failed.append(issue_key)
            continue

        logger.info(
            f"Issue {issue_key} status set to "
            f"{status} with comment {comment}"
        )

    return failed


def main():
    parser = argparse.ArgumentParser(
        description="Perform bulk Jira issue status updates."
    )

    parser.add_argument("-u", "--username", required=True, help="Jira Username")
    parser.add_argument("-p", "--passw", required=True, help="Jira Password. Wrap this in double quotes")
    #pass with double quotes "

    # Exactly one of --jql, --keys or --file must be given
    source = parser.add_mutually_exclusive_group(required=True)

    source.add_argument(
        "-j", "--jql",
        help="Jira JQL search query. Make sure to wrap this query in double quotes and replace the query double quotes with single")

    # Replace any double quotes in the JQL with single quote, pass the entire JQL in double quotes

    source.add_argument(
        "-k", "--keys",
        nargs="+",
        metavar="KEY",
        help="Jira issue keys to act on instead of a JQL query, separated by spaces or commas (e.g. ABC-1 ABC-2 or ABC-1,ABC-2)")

    source.add_argument(
        "-f", "--file",
        metavar="PATH",
        help="Path to a Jira CSV export. Acts on every issue in its 'Issue key' column. Wrap the path in double quotes if it contains spaces")

    parser.add_argument(
        "-l", "--limit",
        type=int,
        default=50,
        help="Maximum number of Jira issues to retrieve with --jql. Ignored with --keys and --file. Default: 50.")

    parser.add_argument(
        "-s", "--status",
        help="Target Jira status name (e.g. 'On Hold'). Pass this identically to how Jira shows and pass it wrapped in double quotes")

    parser.add_argument(
        "-c", "--comment",
        help="Comment to add to each issue. Pass the comment in double quotes")

    parser.add_argument(
        "--search-only",
        action="store_true",
        help="Look up the issues and display results without updating them.")

    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip confirmation before performing updates.")

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Check each issue can move to the target status and display intended updates without making changes.")

    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit must be greater than 0.")

    keys = parse_keys(args.keys) if args.keys is not None else None

    if keys is not None and not keys:
        parser.error("--keys must contain at least one issue key.")

    if args.file is not None:
        try:
            keys = read_keys_from_csv(args.file)
        except (OSError, ValueError, csv.Error) as e:
            parser.error(f"could not read --file '{args.file}': {e}")

        if not keys:
            parser.error(f"--file '{args.file}' contains no issue keys.")

    if args.jql is not None and not args.jql.strip():
        parser.error("--jql must not be empty.")

    if not args.search_only:
        if not args.status or not args.comment:
            parser.error(
                "--status and --comment are required unless "
                "--search-only is specified."
            )

    jira = Jira(url="JIRA-URL", username=args.username, password=args.passw)

    issues = []
    failed = []

    if keys:
        logger.info(f"Looking up {len(keys)} issue keys")

        for key in keys:
            try:
                issues.append(jira.get_issue(key, fields="summary,status"))
            except HTTPError as e:
                logger.error(f"Could not retrieve {key}: {e}")
                failed.append(key)

        logger.info(f"Found {len(issues)} of {len(keys)} issues")
    else:
        logger.info(f"Running JQL query: {args.jql}")

        issues = jira.jql(args.jql, limit=args.limit)["issues"]

        logger.info(
            f"Found {len(issues)} issues "
            f"(search limit: {args.limit})"
        )

    for issue in issues:
        logger.info(f"Found issue: {issue['key']}")

    # Stop before changing anything if any key was mistyped or inaccessible
    if failed:
        logger.error(
            f"No issues were updated. Fix or remove these keys and re-run: "
            f"{', '.join(failed)}"
        )
        raise SystemExit(1)

    if args.search_only:
        logger.info("Search-only mode enabled. No issues will be updated.")
        return

    if args.dry_run:
        logger.info("DRY RUN: No changes will be made.")

        failed = dry_run(jira, issues, args.status, args.comment)

        logger.info(
            f"Dry run complete. {len(issues) - len(failed)} would be updated, "
            f"{len(failed)} would fail."
        )

        if failed:
            logger.error(f"Would fail: {', '.join(failed)}")
            raise SystemExit(1)

        return

    if not args.yes:
        proceed = input(
            "Proceed with bulk updates? Y/N [y]: "
        ).lower()

        if proceed not in ("", "y", "yes"):
            logger.info("Bulk update cancelled.")
            return

    failed = update_issues(jira, issues, args.status, args.comment)

    logger.info(
        f"Bulk update complete. Updated {len(issues) - len(failed)} issues, "
        f"{len(failed)} failed."
    )

    if failed:
        logger.error(f"Failed issues: {', '.join(failed)}")
        raise SystemExit(1)

if __name__ == "__main__":
    main()
