# GitHub Cloud Connector

A simple FastAPI-based cloud connector for GitHub that demonstrates:

- Secure authentication using a Personal Access Token (PAT)
- Real GitHub API integration
- Usable REST endpoints for repository, issue, and commit operations

## Features Implemented

- PAT authentication via environment variables (no hardcoded token)
- Fetch repositories for a user or organization
- Create an issue in a repository
- List issues from a repository
- Fetch commits from a repository
- Health and auth-check endpoints

## Project Structure

```
github_cloud_connector/
	app/
		main.py
		models/
			schemas.py
		routes/
			github_routes.py
		services/
			github_services.py
		utils/
			config.py
	requirements.txt
	.env
```

## Setup Instructions

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Add environment variables in `.env`:

```env
GITHUB_PAT=your_personal_access_token_here
GITHUB_API_BASE_URL=https://api.github.com
REQUEST_TIMEOUT_SECONDS=20
```

## How to Run the Project

1. Start the API server:

```bash
uvicorn app.main:app --reload
```

2. Open Swagger docs:

```
http://127.0.0.1:8000/docs
```

## API Endpoints

- `GET /` : root message
- `GET /github/health` : service health check
- `GET /github/auth-check` : verify PAT by calling GitHub `/user`
- `GET /github/repos?owner=<name>&owner_type=user|org` : fetch repositories
- `POST /github/create-issue` : create an issue
- `GET /github/list-issues?owner=<owner>&repo=<repo>&state=open|closed|all` : list issues
- `GET /github/commits?owner=<owner>&repo=<repo>&branch=<optional>` : list commits

## Sample Request: Create Issue

`POST /github/create-issue`

```json
{
	"owner": "your-github-username",
	"repo": "your-repo-name",
	"title": "Bug: API response mismatch",
	"body": "Steps to reproduce...",
	"labels": ["bug"],
	"assignees": []
}
```

## Notes

- Ensure your PAT has required repository permissions (for private repos or issue creation).
- Error handling is included for timeout, upstream API failures, and invalid inputs.
