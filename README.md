Jira Bulk Updates

A Python command-line utility for performing bulk status updates on Jira issues using Jira Query Language (JQL).

This tool allows you to search for Jira issues, update their statuses, and add comments across multiple issues in a single operation. It also includes search-only and dry-run modes to help verify changes before applying them.

Features
Bulk Status Updates: Update the status of multiple Jira issues using a single JQL query.
Bulk Comments: Add a comment to every issue included in the search results.
JQL Support: Target specific issues using Jira Query Language.
Search-Only Mode: Retrieve and display matching issues without making changes.
Dry-Run Mode: Preview intended updates before executing them.
Confirmation Prompt: Review and approve bulk updates before they are applied.
Configurable Result Limit: Control how many Jira issues are retrieved.
Logging: Display execution details, discovered issues, and update progress.
Requirements
Python 3.8+
Access to a Jira instance
Valid Jira credentials
Permissions to search issues, transition issues, and add comments
Installation
1. Clone the Repository
bash
git clone https://github.com/etaylor224/Jira-Bulk-Updates.git

2. Navigate to the Project Directory
bash
cd Jira-Bulk-Updates

3. Install Dependencies

Install the required Python packages:

bash
pip install -r requirements.txt


The project uses:

atlassian-python-api~=5.0.5
Configuration

Before running the script, configure your Jira instance URL.

Open bulkupdate.py and locate the Jira connection:

python
jira = Jira(url="JIRA-URL", username=args.username, password=args.passw)


Replace JIRA-URL with your Jira instance URL.

For example:

python
jira = Jira(
    url="https://your-company.atlassian.net",
    username=args.username,
    password=args.passw
)


Authentication: The script currently accepts a username and password through command-line arguments. For Jira Cloud, use an API token where appropriate instead of your account password.

Usage

The script is executed from the command line.

bash
python bulkupdate.py [arguments]

Command-Line Arguments
Argument	Description	Required
-u, --username	Jira username or account email	Yes
-p, --passw	Jira password or API token	Yes
-j, --jql	Jira JQL search query	Yes
-l, --limit	Maximum number of issues to retrieve (default: 50)	No
-s, --status	Target Jira status name	Required unless using search-only
-c, --comment	Comment to add to each issue	Required unless using search-only
--search-only	Search and display issues without updating them	No
--dry-run	Preview updates without making changes	No
--yes	Skip the confirmation prompt	No
Examples
1. Search for Jira Issues

Find issues matching a JQL query without making any changes:

bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -j "project = ABC AND status = 'In Progress'" \
    --search-only


The script will display the matching issue keys and exit without modifying any issues.

2. Preview Bulk Updates

Use dry-run mode to see which issues would be updated:

bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -j "project = ABC AND status = 'In Progress'" \
    -s "On Hold" \
    -c "Moving this issue to On Hold." \
    --dry-run


No Jira changes are made when using this option.

3. Perform Bulk Status Updates

Update all matching issues and add a comment to each:

bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -j "project = ABC AND status = 'In Progress'" \
    -s "On Hold" \
    -c "Moving this issue to On Hold."


Before executing the updates, the script prompts for confirmation:

text
Proceed with bulk updates? Y/N [y]:


Enter y or press Enter to proceed.

Enter n to cancel.

4. Update Without Confirmation

If you have already verified your query and want to skip the confirmation prompt:

bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -j "project = ABC AND status = 'In Progress'" \
    -s "On Hold" \
    -c "Bulk update completed." \
    --yes

5. Specify a Custom Issue Limit

By default, the script retrieves up to 50 issues. You can increase or decrease this limit:

bash
python bulkupdate.py \
    -u "user@example.com" \
    -p "YOUR_API_TOKEN" \
    -j "project = ABC AND status = 'In Progress'" \
    -s "On Hold" \
    -c "Moving to On Hold." \
    -l 100

JQL Examples

The script supports standard Jira Query Language queries.

Objective	JQL Query
Find all open issues in a project	project = ABC AND status = Open
Find issues assigned to a user	assignee = "username"
Find unresolved issues	resolution = Unresolved
Find issues with a specific priority	priority = High
Find issues updated in the last 7 days	updated >= -7d
Find issues in a specific status	status = "In Progress"

Note: When passing JQL through the command line, wrap the entire query in double quotes. Use single quotes inside the query when specifying text values.

How It Works

The script follows this general workflow:

Accepts Jira credentials and a JQL query through command-line arguments.
Connects to the configured Jira instance.
Executes the JQL query and retrieves matching issues.
Displays the issue keys returned by Jira.
Checks whether search-only or dry-run mode is enabled.
Requests confirmation unless the --yes argument is supplied.
Updates each matching issue to the requested status.
Adds the specified comment to each issue.
Logs the results of the operation.
Safety Considerations

Bulk updates can affect a large number of Jira issues. Before executing an update:

Run the query with --search-only to verify the matching issues.
Use --dry-run to preview the intended changes.
Verify the target status matches a valid Jira workflow transition.
Start with a smaller issue limit when testing.
Ensure your Jira account has the necessary permissions.
Avoid sharing credentials or API tokens in command history or source control.

Important: The --yes option skips confirmation. Use it only when you have verified the JQL query and intended changes.

Project Structure
text
Jira-Bulk-Updates/
│
├── bulkupdate.py       # Main bulk update script
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation

Logging

The script uses Python's built-in logging module to provide execution details.

Example log output:

text
2026-12-03 10:00:00 [INFO] - Running JQL query: project = ABC
2026-12-03 10:00:01 [INFO] - Found 3 issues (search limit: 50)
2026-12-03 10:00:01 [INFO] - Found issue: ABC-101
2026-12-03 10:00:01 [INFO] - Found issue: ABC-102
2026-12-03 10:00:01 [INFO] - Found issue: ABC-103
2026-12-03 10:00:05 [INFO] - Bulk update complete. Updated 3 issues.

Troubleshooting
Issue	Possible Solution
Authentication failure	Verify your Jira username and API token.
Connection failure	Verify the Jira instance URL and network connectivity.
No issues returned	Review your JQL query and project permissions.
Invalid status transition	Verify that the requested status is available through the issue's workflow.
Permission errors	Ensure your account can transition issues and add comments.
Missing required arguments	Supply --status and --comment unless using --search-only.
Dependencies
Python
Atlassian Python API
Jira Query Language (JQL)
Contributing

Contributions, suggestions, and bug reports are welcome.

Fork the repository.
Create a feature branch.
Commit your changes.
Submit a pull request.
License

No license is currently specified in this repository. Please contact the repository owner regarding usage, modification, and redistribution permissions.

Repository: https://github.com/etaylor224/Jira-Bulk-Updates
