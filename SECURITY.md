# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| Latest  | ✅ Yes |

## Reporting a Vulnerability

If you discover a security vulnerability, please do NOT open a public issue.

Instead contact via LinkedIn: https://www.linkedin.com/in/kshitij-joshi-13378538/

Please include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact

We will respond within 48 hours.

## Security Practices

- All secrets stored in `.env` — never committed to git
- `.gitignore` excludes all sensitive files
- Parameterized queries prevent SQL injection
- GCP firewall rules restrict database access
- Oracle triggers enforce data integrity rules
- Static IP assigned to Oracle VM
- API keys rotated every 90 days
