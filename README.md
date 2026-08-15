# DorkScout-CLI
DorkScout is a security research tool for discovering potentially exposed secrets, API keys, credentials, and sensitive configuration files on GitHub. It provides both a CLI and web interface for authorized security testing, automated scanning, result analysis, and JSON reporting.

<p align="center">
  <img src="https://raw.githubusercontent.com/yourusername/dorkscout/main/assets/logo.png" alt="DorkScout" width="200">
</p>

<h1 align="center">DorkScout</h1>

<p align="center">
  <b>Automated GitHub Secret Discovery</b><br>
  CLI Tool &amp; Web Application for Security Research
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#installation">Installation</a> •
  <a href="#cli-usage">CLI Usage</a> •
  <a href="#web-usage">Web Usage</a> •
  <a href="#api-reference">API</a> •
  <a href="#deployment">Deployment</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/platform-linux%20%7C%20macos%20%7C%20windows-lightgrey.svg" alt="Platforms">
</p>

---

## Description

**DorkScout** is a security research tool designed to help authorized security researchers identify potentially exposed secrets, API keys, credentials, and sensitive configuration data indexed by GitHub.

It is available in two forms:

| Version | Best For                                                    | Interface |
| ------- | ----------------------------------------------------------- | --------- |
| **CLI** | Automation, scripting, CI/CD pipelines                      | Terminal  |
| **Web** | Visual analysis, quick scans, and interactive investigation | Browser   |

DorkScout uses curated GitHub search patterns ("dorks") to locate potentially sensitive files and content within authorized targets.

> **Important:** DorkScout is intended for authorized security research, defensive security, and responsible disclosure only.

## Features

### Core Capabilities

* 🔍 **50+ Curated Dorks** — Search patterns covering cloud credentials, databases, private keys, API tokens, configuration files, and CI/CD secrets.
* 🎯 **Targeted Scanning** — Scope searches to organizations, users, or domains.
* 🧠 **Smart Rate Limiting** — Handles GitHub API limits with delays and backoff.
* 📊 **Multiple Outputs** — Colored terminal output and JSON export through the CLI, plus an interactive web dashboard.
* 🔧 **Extensible** — Add and maintain custom search patterns easily.
* 📈 **Real-Time Monitoring** — Monitor scan progress and GitHub API quota from the web interface.

### Secret Types Detected

| Category             | Examples                                                 |
| -------------------- | -------------------------------------------------------- |
| ☁️ Cloud Credentials | AWS access keys, GCP service accounts, Azure credentials |
| 🗄️ Database         | MySQL, PostgreSQL, MongoDB, Redis connection strings     |
| 🔐 Private Keys      | RSA, DSA, EC, OpenSSH, PGP private keys                  |
| 🔑 API Keys          | Generic API keys, bearer tokens, authentication tokens   |
| ⚙️ Config Files      | `.env`, `database.yml`, Django `SECRET_KEY`              |
| 🔄 CI/CD Secrets     | Travis CI, GitHub Actions, CircleCI tokens               |

---

## Installation

### Prerequisites

* Python 3.8 or higher
* `pip`
* Git
* GitHub Personal Access Token for authenticated API access

### Quick Install

```bash
# Clone repository
git clone https://github.com/yourusername/dorkscout.git
cd dorkscout

# Create virtual environment
python -m venv venv

# Activate on Linux/macOS
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Project Structure

```text
dorkscout/
├── dorkscout.py          # CLI tool
├── app.py                # Web backend (Flask)
├── dorks.txt             # CLI dork list
├── dorks.json            # Web dork library
├── requirements.txt      # Python dependencies
├── static/
│   ├── index.html        # Web frontend
│   ├── app.js            # Frontend JavaScript
│   └── style.css         # Frontend styles
└── README.md
```

---

## GitHub Token Setup

DorkScout can use a GitHub Personal Access Token to authenticate API requests.

For public repository searches, the minimum required permissions should be used. Private repository access should only be enabled when you are explicitly authorized to assess those repositories.

### Create a Token

1. Open GitHub **Settings**.
2. Go to **Developer settings**.
3. Open **Personal access tokens**.
4. Create a token appropriate for your authorized use case.
5. Store the token securely.
6. Never commit the token to source control.

### CLI Token

Using an environment variable is recommended:

```bash
export GITHUB_TOKEN="your_token_here"
```

Alternatively, pass the token directly:

```bash
python dorkscout.py --token "your_token_here"
```

### Web Token

Enter the GitHub Personal Access Token into the token field in the web interface and use the validation control before starting a scan.

> **Security:** Treat GitHub tokens as passwords. Do not place real tokens in README files, shell history, screenshots, logs, issue reports, or source code.

---

# CLI Usage

## Basic Commands

### Global Search

```bash
python dorkscout.py
```

### Organization Scan

```bash
python dorkscout.py -t "org:github"
```

### User Scan

```bash
python dorkscout.py -t "user:octocat"
```

### Domain Search

```bash
python dorkscout.py -t "example.com"
```

### Save Results

```bash
python dorkscout.py -t "org:target" -o findings.json
```

## Command Reference

| Option     | Short | Description                  | Default        |
| ---------- | ----- | ---------------------------- | -------------- |
| `--target` | `-t`  | Search scope                 | None / global  |
| `--dorks`  | `-d`  | Custom dorks file            | `dorks.txt`    |
| `--output` | `-o`  | JSON output file             | `results.json` |
| `--token`  | —     | GitHub Personal Access Token | `GITHUB_TOKEN` |
| `--help`   | `-h`  | Display help                 | —              |

---

## Custom Dorks

Create a custom dork file:

```text
# my_dorks.txt

"internal.company.com"
filename:custom.config
"COMPANY_API_KEY"
```

Run the scan with your custom dork list:

```bash
python dorkscout.py -t "org:mycompany" -d my_dorks.txt
```

Only use custom dorks against targets you are authorized to assess.

---

## Automation

### Linux/macOS Cron

Open your crontab:

```bash
crontab -e
```

Example scheduled scan:

```cron
0 2 * * * cd /path/to/dorkscout && /path/to/venv/bin/python dorkscout.py -t "org:target" -o results.json
```

### Windows Task Scheduler

Create `scan.bat`:

```batch
cd C:\path\to\dorkscout
python dorkscout.py -t "org:target" -o "results.json"
```

Schedule the batch file using Windows Task Scheduler.

---

## CLI Output

Example terminal output:

```text
[+] Found match for: filename:.env AWS_ACCESS
    Repository: company/legacy-app
    File: config/.env
    URL: https://github.com/company/legacy-app/blob/main/.env
```

### JSON Output

Results are exported in a structure similar to:

```json
{
  "scan_info": {
    "timestamp": "2024-01-15T10:30:00",
    "target": "org:targetcorp",
    "total_findings": 42
  },
  "findings": [
    {
      "dork": "filename:.env AWS_ACCESS",
      "repository": "targetcorp/legacy-app",
      "file_path": "config/.env",
      "file_url": "https://github.com/...",
      "matches": [
        "REDACTED"
      ]
    }
  ]
}
```

> Avoid storing real secrets in example output, documentation, logs, or public issue reports.

---

# Web Usage

## Start the Server

```bash
python app.py
```

Open the application at:

```text
http://localhost:5000
```

## Dashboard Walkthrough

### 1. Configuration

* Enter your authorized GitHub token.
* Set the target scope, such as `org:company`, `user:name`, or a domain.
* Validate the token before scanning.

### 2. Select Dorks

Open **Dork Library** and:

* Browse available categories.
* Select the search patterns you need.
* Filter by severity.
* Review the selected patterns before scanning.

### 3. Run Scan

* Click **Run Scan**.
* Monitor progress through the scan interface.
* Review findings as they are discovered.

### 4. Analyze Results

The dashboard provides:

* Scan statistics.
* Recent findings.
* Search and filtering.
* Code previews.
* JSON export.

## Web Interface Features

| Feature               | Description                |
| --------------------- | -------------------------- |
| 📊 Statistics Cards   | Live counts by severity    |
| 🔍 Dork Library       | Browse 50+ search patterns |
| 📈 Rate Limit Monitor | Monitor GitHub API quota   |
| 🔎 Result Filtering   | Search and sort findings   |
| 💾 Export             | Download results as JSON   |
| ⚙️ Settings           | Configure scan behavior    |

## Settings

The Settings panel provides options such as:

* **Results per dork:** 1–100, default 10
* **Request delay:** 0–60 seconds, default 2
* **Auto-scroll:** Automatically follow new findings
* **Code previews:** Display matched content
* **Dark mode:** Toggle the application theme

---

# API Reference

The web application exposes a REST API.

## Base URL

```text
http://localhost:5000/api
```

## Get Dorks

```http
GET /api/dorks
```

Returns available dorks organized by category.

## Check Rate Limit

```http
POST /api/rate-limit
Content-Type: application/json
```

Request:

```json
{
  "token": "your_token"
}
```

## Search

```http
POST /api/search
Content-Type: application/json
```

Request:

```json
{
  "token": "your_token",
  "dork": "filename:.env",
  "target": "org:company",
  "per_page": 30
}
```

## Batch Search

```http
POST /api/batch-search
Content-Type: application/json
```

Request:

```json
{
  "token": "your_token",
  "dorks": [
    {
      "query": "AKIA"
    },
    {
      "query": "filename:.env"
    }
  ],
  "target": "org:company",
  "delay": 2
}
```

> API endpoints should only be exposed to trusted users and should not be deployed publicly without appropriate authentication and access controls.

---

# Deployment

## CLI Deployment

The CLI does not require a server. It can run directly on a system with Python and the required dependencies installed.

## Web Development

```bash
export FLASK_ENV=development
export FLASK_DEBUG=1
python app.py
```

## Production with Gunicorn

Install Gunicorn:

```bash
pip install gunicorn
```

Start the application:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

For production deployments, place the application behind an appropriate reverse proxy and configure authentication, HTTPS, logging, and network access controls.

## Docker

Example `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Build the image:

```bash
docker build -t dorkscout .
```

Run it:

```bash
docker run -p 5000:5000 dorkscout
```

## Heroku

Create a `Procfile`:

```text
web: gunicorn app:app
```

Then deploy using your configured Heroku workflow.

---

# Rate Limiting

GitHub API limits can vary depending on the API endpoint, authentication method, account, and current GitHub policies.

DorkScout is designed to:

* Monitor remaining API requests.
* Introduce configurable delays.
* Pause when limits are reached or approaching exhaustion.
* Resume after the applicable reset period.
* Display rate-limit status to the user.

Always verify current limits against GitHub's official API documentation rather than relying on hard-coded values.

---

# Troubleshooting

| Issue                 | Solution                                                          |
| --------------------- | ----------------------------------------------------------------- |
| `Token required`      | Set `GITHUB_TOKEN` or provide `--token`                           |
| `Rate limit exceeded` | Wait for the applicable reset period and review request frequency |
| No results found      | Check the target syntax and try a broader authorized scope        |
| Port already in use   | Run Flask on another port, such as `8080`                         |
| CORS errors           | Ensure the required Flask CORS dependency is installed            |

## Debug Mode

### CLI

```bash
python -v dorkscout.py 2>&1 | tee debug.log
```

### Web

```bash
export FLASK_DEBUG=1
python app.py
```

Do not enable debug mode on an internet-facing production server.

---

# Security Considerations

> ⚠️ **IMPORTANT: AUTHORIZATION REQUIRED**

DorkScout can identify potentially sensitive information. Use it only against repositories, organizations, accounts, and systems that you own or have explicit authorization to assess.

Unauthorized scanning or access may violate laws, contracts, platform policies, or organizational rules.

Potentially applicable laws may include:

* Computer Fraud and Abuse Act (CFAA) — United States
* Computer Misuse Act — United Kingdom
* Comparable computer misuse and unauthorized-access laws in other jurisdictions

This project is intended for legitimate security research, defensive security, authorized penetration testing, education, and responsible disclosure.

## Best Practices

### Verify Authorization

Confirm that you have permission to scan the target before running DorkScout.

### Secure Findings

Treat discovered credentials and secrets as highly sensitive information. Encrypt stored results and restrict access.

### Responsible Disclosure

If you discover an exposed secret belonging to an organization, follow its security disclosure process or an appropriate coordinated disclosure process.

### Minimize Impact

Use reasonable request delays and avoid unnecessary scanning.

### Delete Sensitive Data

Remove sensitive findings after they have been appropriately reported and are no longer required.

---

# Token Security

Never commit GitHub tokens to version control.

Recommended practices:

* Use environment variables.
* Use secret managers or secure vaults for deployments.
* Use the minimum required permissions.
* Rotate tokens regularly.
* Revoke tokens immediately if they are exposed.
* Never place real credentials in documentation or examples.

Consider adding sensitive local files to `.gitignore`:

```gitignore
.env
*.log
results.json
findings.json
venv/
__pycache__/
```

---

# Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a feature branch:

```bash
git checkout -b feature/AmazingFeature
```

3. Make your changes.
4. Commit your changes:

```bash
git commit -m "Add AmazingFeature"
```

5. Push the branch:

```bash
git push origin feature/AmazingFeature
```

6. Open a Pull Request.

Please ensure that contributions preserve the project's security and responsible-use requirements.

---

# License

DorkScout is released under the **MIT License**.

See the `LICENSE` file for the full license text.

---

## Disclaimer

DorkScout is provided for authorized security research and defensive purposes. The maintainers are not responsible for misuse of the software, unauthorized scanning, unauthorized access, or handling of credentials discovered through its use.

**Always obtain permission before scanning targets you do not own.**
