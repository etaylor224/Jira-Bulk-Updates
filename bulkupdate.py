from atlassian import Jira
from requests.exceptions import HTTPError, RequestException
import logging
import argparse


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] - %(message)s",
)
logger = logging.getLogger(__name__)


def parse_keys(raw_keys):
    """Accept space and/or comma separated keys; uppercase and de-duplicate them."""
    keys = " ".join(raw_keys).replace(",", " ").upper().split()
    return list(dict.fromkeys(keys))


def get_issues_by_key(jira, keys):
    """Look up each key. Returns (issues found, keys that failed)."""
    issues = []
    failed = []

    for key in keys:
        try:
            issues.append(jira.get_issue(key, fields="summary,status"))
        except HTTPError as e:
            logger.error(f"Could not retrieve {key}: {e}")
            failed.append(key)

    return issues, failed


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

    # Exactly one of --jql or --keys must be given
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

    parser.add_argument(
        "-l", "--limit",
        type=int,
        default=50,
        help="Maximum number of Jira issues to retrieve with --jql. Ignored with --keys. Default: 50.")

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

    if args.jql is not None and not args.jql.strip():
        parser.error("--jql must not be empty.")

    if not args.search_only:
        if not args.status or not args.comment:
            parser.error(
                "--status and --comment are required unless "
                "--search-only is specified."
            )

    jira = Jira(url="JIRA-URL", username=args.username, password=args.passw)

    if keys:
        logger.info(f"Looking up {len(keys)} issue keys")

        issue_list, failed_keys = get_issues_by_key(jira, keys)

        logger.info(f"Found {len(issue_list)} of {len(keys)} issues")
    else:
        logger.info(f"Running JQL query: {args.jql}")

        issue_list = jira.jql(args.jql, limit=args.limit)["issues"]
        failed_keys = []

        logger.info(
            f"Found {len(issue_list)} issues "
            f"(search limit: {args.limit})"
        )

    for issue in issue_list:
        logger.info(f"Found issue: {issue['key']}")

    # Stop before changing anything if any key was mistyped or inaccessible
    if failed_keys:
        logger.error(
            f"No issues were updated. Fix or remove these keys and re-run: "
            f"{', '.join(failed_keys)}"
        )
        raise SystemExit(1)

    if args.search_only:
        logger.info("Search-only mode enabled. No issues will be updated.")
        return

    if args.dry_run:
        logger.info("DRY RUN: No changes will be made.")

        failed = dry_run(jira, issue_list, args.status, args.comment)

        logger.info(
            f"Dry run complete. {len(issue_list) - len(failed)} would be updated, "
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

    failed = update_issues(jira, issue_list, args.status, args.comment)

    logger.info(
        f"Bulk update complete. Updated {len(issue_list) - len(failed)} issues, "
        f"{len(failed)} failed."
    )

    if failed:
        logger.error(f"Failed issues: {', '.join(failed)}")
        raise SystemExit(1)

if __name__ == "__main__":
    main()
