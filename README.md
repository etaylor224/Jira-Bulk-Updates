# Jira Bulk Updates

A Python command-line utility for performing bulk status updates and
adding comments to Jira issues, selected either with Jira Query Language
(JQL) or by passing a list of issue keys.

Jira Bulk Updates allows you to target multiple issues, review the
results, and apply status transitions and comments across all of them in
a single operation.

The utility includes search-only and dry-run modes to help verify
changes before modifying Jira issues.

## Features

-   **Bulk Status Updates:** Transition multiple Jira issues to a
    specified status.
-   **Bulk Comments:** Add the same comment to every targeted issue.
-   **JQL Support:** Target issues using Jira Query Language.
-   **Issue Key Support:** Target specific issues by passing their keys
    instead of a JQL query.
-   **Search-Only Mode:** Retrieve and display matching issues without
    modifying them.
-   **Dry-Run Mode:** Check that each issue can move to the target status
    and preview intended updates before execution.
-   **Confirmation Prompt:** Review and approve bulk changes before they
    are applied.
-   **Failure Handling:** Log and skip issues that fail to update, then
    list them at the end of the run.
-   **Configurable Result Limit:** Control the maximum number of issues
    retrieved by a JQL query.
-   **Logging:** Display discovered issues, execution details, and
    update progress.

## Requirements

-   Python 3.9 or newer
-   Access to a Jira instance
-   Valid Jira credentials
-   Jira permissions to search issues, transition issues, and add
    comments
-   Atlassian Python API

## Installation

### 1. Clone the Repository

``` bash
git clone https://github.com/etaylor224/Jira-Bulk-Updates.git
```

### 2. Navigate to the Project Directory

``` bash
cd Jira-Bulk-Updates
```

### 3. Install Dependencies

``` bash
pip install -r requirements.txt
```

The project currently uses:

``` text
atlassian-python-api~=5.0.5
```

## Configuration

Before running the utility, configure the Jira instance URL.

Open `bulkupdate.py` and locate the Jira connection:

``` python
jira = Jira(url="JIRA-URL", username=args.username, password=args.passw)
```

Replace `JIRA-URL` with your Jira instance URL. For example:

``` python
jira = Jira(
    url="https://your-company.atlassian.net",
    username=args.username,
    password=args.passw
)
```

### Authentication

Credentials are supplied through command-line arguments:

-   `--username`: Jira username or account email.
-   `--passw`: Jira password or API token.

For Jira Cloud, use an API token where appropriate instead of your
account password.

**Security note:** Avoid storing credentials in source control or
exposing them through shared command history.

## Usage

Run the utility from the command line:

``` bash
python bulkupdate.py [arguments]
```

### Command-Line Arguments

| Argument | Description | Required |
| --- | --- | --- |
| `-u`, `--username` | Jira username or account email | Yes |
| `-p`, `--passw` | Jira password or API token | Yes |
| `-j`, `--jql` | Jira JQL search query | Either `--jql` or `--keys` |
| `-k`, `--keys` | Jira issue keys, separated by spaces or commas | Either `--jql` or `--keys` |
| `-l`, `--limit` | Maximum number of issues to retrieve with `--jql` (default: 50). Ignored with `--keys` | No |
| `-s`, `--status` | Target Jira status name | Required unless using `--search-only` |
| `-c`, `--comment` | Comment to add to each issue | Required unless using `--search-only` |
| `--search-only` | Look up and display issues without updating them | No |
| `--dry-run` | Check each issue can move to the target status and preview updates without making changes | No |
| `--yes` | Skip the confirmation prompt | No |

Supply exactly one of `--jql` or `--keys`. Using both, or neither, is an
error.

### Examples

#### 1. Search for Jira Issues

Find issues matching a JQL query without making changes:

``` bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -j "project = ABC AND status = 'In Progress'" \
    --search-only
```

The utility connects to Jira, executes the JQL query, displays matching
issue keys, and exits without modifying issues.

#### 2. Preview Bulk Updates

Use dry-run mode to see which issues would be updated:

``` bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -j "project = ABC AND status = 'In Progress'" \
    -s "On Hold" \
    -c "Moving this issue to On Hold." \
    --dry-run
```

The utility asks Jira whether each issue can move to the target status,
displays the intended transition and comment for those that can, and
lists any that cannot. No Jira changes are made in dry-run mode.

**Note:** A dry run cannot detect every problem. Jira may still reject an
update, for example if the transition has a required field or does not
accept a comment.

#### 3. Perform Bulk Status Updates

Update all matching issues and add a comment to each:

``` bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -j "project = ABC AND status = 'In Progress'" \
    -s "On Hold" \
    -c "Moving this issue to On Hold."
```

Before executing the updates, the utility prompts for confirmation:

``` text
Proceed with bulk updates? Y/N [y]:
```

-   Enter `y` or press Enter to proceed.
-   Enter `n` to cancel.

#### 4. Update Specific Issues by Key

Use `-k` or `--keys` to act on specific issues instead of a JQL query:

``` bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -k ABC-101 ABC-102 ABC-103 \
    -s "On Hold" \
    -c "Moving this issue to On Hold."
```

Keys can also be separated by commas, such as `-k ABC-101,ABC-102`. Keys
are not case-sensitive, and duplicates are removed.

Every key is looked up before any updates are made. If any key cannot be
retrieved, the utility lists the problem keys and exits without updating
any issues.

`--search-only`, `--dry-run`, and `--yes` work the same way with keys.

#### 5. Update Without Confirmation

Use `--yes` to skip the confirmation prompt:

``` bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -j "project = ABC AND status = 'In Progress'" \
    -s "On Hold" \
    -c "Bulk update completed." \
    --yes
```

**Warning:** This immediately executes the updates without requesting
confirmation.

#### 6. Specify a Custom Issue Limit

By default, a JQL query retrieves up to 50 issues. Use `-l` or `--limit`
to change the result limit:

``` bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -j "project = ABC AND status = 'In Progress'" \
    -s "On Hold" \
    -c "Moving to On Hold." \
    -l 100
```

The limit must be greater than zero. It does not apply to `--keys`; all
supplied keys are processed.

## JQL Examples

The utility supports standard Jira Query Language queries.

| Objective | JQL Query |
| --- | --- |
| Find all open issues in a project | `project = ABC AND status = Open` |
| Find issues assigned to a user | `assignee = 'username'` |
| Find unresolved issues | `resolution = Unresolved` |
| Find issues with a specific priority | `priority = High` |
| Find issues updated in the last 7 days | `updated >= -7d` |
| Find issues in a specific status | `status = 'In Progress'` |

**Note:** Wrap the entire JQL query in double quotes when passing it
through the command line. Use single quotes inside the query when
specifying text values.

## How It Works

The utility follows this workflow:

1.  Accepts Jira credentials and either a JQL query or a list of issue
    keys through command-line arguments.
2.  Connects to the configured Jira instance.
3.  Executes the JQL query, or looks up each supplied key.
4.  Displays the issue keys returned by Jira.
5.  Exits without making changes if any supplied key could not be
    retrieved.
6.  In search-only mode, exits without making changes.
7.  In dry-run mode, checks that each issue can move to the requested
    status, reports the results, and exits without making changes.
8.  Requests confirmation unless `--yes` is supplied.
9.  Transitions each issue to the requested status and adds the
    specified comment. Issues that fail are logged and skipped.
10. Logs the number of issues updated and lists any that failed.

### Execution Modes

| Mode | Retrieves Issues | Checks Status Is Available | Updates Status | Adds Comments |
| --- | --- | --- | --- | --- |
| Standard | Yes | During update | Yes | Yes |
| `--search-only` | Yes | No | No | No |
| `--dry-run` | Yes | Yes | No | No |
| `--yes` | Yes | During update | Yes | Yes |

### Exit Codes

| Code | Meaning |
| --- | --- |
| `0` | Completed successfully, or cancelled at the confirmation prompt |
| `1` | A key could not be retrieved, an issue failed to update, a dry run found an issue that would fail, or an unexpected error occurred |
| `2` | Invalid or missing command-line arguments |

## Logging

The utility uses Python's built-in `logging` module to provide execution
details.

Example output, where one issue could not be updated:

``` text
2026-12-03 10:00:00,000 [INFO] - Looking up 3 issue keys
2026-12-03 10:00:01,000 [INFO] - Found 3 of 3 issues
2026-12-03 10:00:01,000 [INFO] - Found issue: ABC-101
2026-12-03 10:00:01,000 [INFO] - Found issue: ABC-102
2026-12-03 10:00:01,000 [INFO] - Found issue: ABC-103
2026-12-03 10:00:04,000 [INFO] - Updating ABC-101
2026-12-03 10:00:04,000 [INFO] - Issue ABC-101 status set to On Hold with comment Waiting on vendor
2026-12-03 10:00:04,000 [INFO] - Updating ABC-102
2026-12-03 10:00:05,000 [ERROR] - Failed to update ABC-102: No transition of issue ABC-102 matches status or transition name 'On Hold'. Available transitions: 'Close' -> 'Closed'
2026-12-03 10:00:05,000 [INFO] - Updating ABC-103
2026-12-03 10:00:05,000 [INFO] - Issue ABC-103 status set to On Hold with comment Waiting on vendor
2026-12-03 10:00:05,000 [INFO] - Bulk update complete. Updated 2 issues, 1 failed.
2026-12-03 10:00:05,000 [ERROR] - Failed issues: ABC-102
```

## Safety Considerations

Bulk updates can affect a large number of Jira issues. Before executing
an update:

1.  Run with `--search-only` to verify the targeted issues.
2.  Use `--dry-run` to preview the intended changes and confirm that the
    target status is available for each issue.
3.  Test on a single issue first, using `--keys`, and confirm that both
    the status and the comment were applied.
4.  Ensure your Jira account has the necessary permissions.
5.  Avoid sharing credentials or API tokens in command history or source
    control.

**Important:** The `--yes` option skips confirmation. Use it only after
verifying the targeted issues and intended changes.

## Troubleshooting

| Issue | Possible Solution |
| --- | --- |
| Authentication failure | Verify your Jira username and API token. |
| Connection failure | Verify the Jira instance URL and network connectivity. |
| No issues returned | Review your JQL query and project permissions. |
| `Could not retrieve` a key | Check the key for typos and confirm your account can view the issue. No issues are updated until the key is fixed or removed. |
| Invalid status transition | Verify that the requested status is available through the issue's workflow. Use `--dry-run` to find affected issues. |
| Some issues failed to update | Review the logged error for each key under `Failed issues`, then re-run with `--keys` for just those issues. |
| Comment rejected or missing | Check that the workflow transition's screen allows comments. |
| Permission errors | Ensure your account can transition issues and add comments. |
| Missing required arguments | Supply either `--jql` or `--keys`, plus `--status` and `--comment` unless using `--search-only`. |

## Project Structure

``` text
Jira-Bulk-Updates/
├── bulkupdate.py       # Main bulk update script
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

## Dependencies

-   Python
-   [Atlassian Python API](https://atlassian-python-api.readthedocs.io/)
-   Jira Query Language (JQL)

## Contributing

Contributions, suggestions, and bug reports are welcome.

1.  Fork the repository.
2.  Create a feature branch.
3.  Commit your changes.
4.  Submit a pull request.

## License

No license is currently specified in this repository. Please contact the
repository owner regarding usage, modification, and redistribution
permissions.

## Repository

<https://github.com/etaylor224/Jira-Bulk-Updates>
