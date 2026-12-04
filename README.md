# Jira Bulk Updates

A Python command-line utility for performing bulk status updates and
adding comments to Jira issues using Jira Query Language (JQL).

Jira Bulk Updates allows you to search for multiple issues, review the
results, and apply status transitions and comments across all matching
issues in a single operation.

The utility includes search-only and dry-run modes to help verify
changes before modifying Jira issues.

## Features

-   **Bulk Status Updates:** Transition multiple Jira issues to a
    specified status.
-   **Bulk Comments:** Add the same comment to every issue returned by a
    JQL query.
-   **JQL Support:** Target issues using Jira Query Language.
-   **Search-Only Mode:** Retrieve and display matching issues without
    modifying them.
-   **Dry-Run Mode:** Preview intended updates before execution.
-   **Confirmation Prompt:** Review and approve bulk changes before they
    are applied.
-   **Configurable Result Limit:** Control the maximum number of issues
    retrieved.
-   **Logging:** Display discovered issues, execution details, and
    update progress.

## Requirements

-   Python 3.8 or newer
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

  -----------------------------------------------------------------------
  Argument                Description             Required
  ----------------------- ----------------------- -----------------------
  `-u`, `--username`      Jira username or        Yes
                          account email           

  `-p`, `--passw`         Jira password or API    Yes
                          token                   

  `-j`, `--jql`           Jira JQL search query   Yes

  `-l`, `--limit`         Maximum number of       No
                          issues to retrieve      
                          (default: 50)           

  `-s`, `--status`        Target Jira status name Required unless using
                                                  search-only

  `-c`, `--comment`       Comment to add to each  Required unless using
                          issue                   search-only

  `--search-only`         Search and display      No
                          issues without updating 
                          them                    

  `--dry-run`             Preview intended        No
                          updates without making  
                          changes                 

  `--yes`                 Skip the confirmation   No
                          prompt                  
  -----------------------------------------------------------------------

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

The utility displays the intended status transition and comment for each
matching issue. No Jira changes are made in dry-run mode.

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

#### 4. Update Without Confirmation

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

#### 5. Specify a Custom Issue Limit

By default, the utility retrieves up to 50 issues. Use `-l` or `--limit`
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

The limit must be greater than zero.

## JQL Examples

The utility supports standard Jira Query Language queries.

  -----------------------------------------------------------------------
  Objective                           JQL Query
  ----------------------------------- -----------------------------------
  Find all open issues in a project   `project = ABC AND status = Open`

  Find issues assigned to a user      `assignee = "username"`

  Find unresolved issues              `resolution = Unresolved`

  Find issues with a specific         `priority = High`
  priority                            

  Find issues updated in the last 7   `updated >= -7d`
  days                                

  Find issues in a specific status    `status = "In Progress"`
  -----------------------------------------------------------------------

**Note:** Wrap the entire JQL query in double quotes when passing it
through the command line. Use single quotes inside the query when
specifying text values.

## How It Works

The utility follows this workflow:

1.  Accepts Jira credentials and a JQL query through command-line
    arguments.
2.  Connects to the configured Jira instance.
3.  Executes the JQL query and retrieves matching issues.
4.  Displays the issue keys returned by Jira.
5.  Checks whether search-only or dry-run mode is enabled.
6.  Requests confirmation unless `--yes` is supplied.
7.  Iterates through the matching issues.
8.  Transitions each issue to the requested status.
9.  Adds the specified comment to each issue.
10. Logs the results of the operation.

### Execution Modes

  Mode              Searches Jira   Updates Status   Adds Comments
  ----------------- --------------- ---------------- ---------------
  Standard          Yes             Yes              Yes
  `--search-only`   Yes             No               No
  `--dry-run`       Yes             No               No
  `--yes`           Yes             Yes              Yes

## Logging

The utility uses Python's built-in `logging` module to provide execution
details.

Example output:

``` text
2026-12-03 10:00:00 [INFO] - Running JQL query: project = ABC
2026-12-03 10:00:01 [INFO] - Found 3 issues (search limit: 50)
2026-12-03 10:00:01 [INFO] - Found issue: ABC-101
2026-12-03 10:00:01 [INFO] - Found issue: ABC-102
2026-12-03 10:00:01 [INFO] - Found issue: ABC-103
2026-12-03 10:00:05 [INFO] - Bulk update complete. Updated 3 issues.
```

## Safety Considerations

Bulk updates can affect a large number of Jira issues. Before executing
an update:

1.  Run the query with `--search-only` to verify the matching issues.
2.  Use `--dry-run` to preview the intended changes.
3.  Verify that the target status is available through the issue's Jira
    workflow.
4.  Start with a smaller issue limit when testing.
5.  Ensure your Jira account has the necessary permissions.
6.  Avoid sharing credentials or API tokens in command history or source
    control.

**Important:** The `--yes` option skips confirmation. Use it only after
verifying the JQL query and intended changes.

## Troubleshooting

  -----------------------------------------------------------------------
  Issue                               Possible Solution
  ----------------------------------- -----------------------------------
  Authentication failure              Verify your Jira username and API
                                      token.

  Connection failure                  Verify the Jira instance URL and
                                      network connectivity.

  No issues returned                  Review your JQL query and project
                                      permissions.

  Invalid status transition           Verify that the requested status is
                                      available through the issue's
                                      workflow.

  Permission errors                   Ensure your account can transition
                                      issues and add comments.

  Missing required arguments          Supply `--status` and `--comment`
                                      unless using `--search-only`.
  -----------------------------------------------------------------------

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
