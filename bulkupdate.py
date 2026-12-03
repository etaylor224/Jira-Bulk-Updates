from atlassian import Jira
import logging
import argparse


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] - %(message)s",
)
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(
        description="Perform bulk Jira issue status updates."
    )

    parser.add_argument("-u", "--username", required=True, help="Jira Username")
    parser.add_argument("-p", "--passw", required=True, help="Jira Password. Wrap this in double quotes")
    #pass with double quotes "

    parser.add_argument(
        "-j", "--jql",
        required=True,
        help="Jira JQL search query. Make sure to wrap this query in double quotes and replace the query double quotes with single")

    # Repleace any double quotes in the JQL with single quote, pass the entire JQL in double quotes

    parser.add_argument(
        "-l", "--limit",
        type=int,
        default=50,
        help="Maximum number of Jira issues to retrieve. Default: 50.")

    parser.add_argument(
        "-s", "--status",
        help="Target Jira status name (e.g. 'On Hold'). Pass this identically to how Jira shows and pass it wrapped in double quotes")

    parser.add_argument(
        "-c", "--comment",
        help="Comment to add to each issue. Pass the comment in double quotes")

    parser.add_argument(
        "--search-only",
        action="store_true",
        help="Search Jira and display results without updating issues.")

    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip confirmation before performing updates.")

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Display intended updates without making changes.")

    args = parser.parse_args()

    if args.limit < 1:
        parser.error("--limit must be greater than 0.")

    if not args.search_only:
        if not args.status or not args.comment:
            parser.error(
                "--status and --comment are required unless "
                "--search-only is specified."
            )

    logger.info(f"Running JQL query: {args.jql}")

    jira = Jira(url="JIRA-URL", username=args.username, password=args.passw)

    issues = jira.jql(args.jql, limit=args.limit)
    issue_list = issues["issues"]

    logger.info(
        f"Found {len(issue_list)} issues "
        f"(search limit: {args.limit})"
    )

    for issue in issue_list:
        logger.info(f"Found issue: {issue['key']}")

    if args.search_only:
        logger.info("Search-only mode enabled. No issues will be updated.")
        return

    if args.dry_run:
        logger.info("DRY RUN: No changes will be made.")

        for issue in issue_list:
            logger.info(
                f"[DRY RUN] Would update {issue['key']} "
                f"to status '{args.status}' "
                f"with comment '{args.comment}'"
            )

        return

    if not args.yes:
        proceed = input(
            "Proceed with bulk updates? Y/N [y]: "
        ).lower()

        if proceed not in ("", "y", "yes"):
            logger.info("Bulk update cancelled.")
            return

    for issue in issue_list:
        issue_key = issue["key"]

        logger.info(f"Updating {issue_key}")

        jira.set_issue_status(
            issue_key=issue_key,
            status_name=args.status,
            update={
                "comment": [{"add": {"body": args.comment}}]})

        logger.info(
            f"Issue {issue_key} status set to "
            f"{args.status} with comment {args.comment}"
        )

    logger.info(f"Bulk update complete. Updated {len(issue_list)} issues.")

if __name__ == "__main__":
    main()
