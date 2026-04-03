from fastapi import APIRouter, Query

from app.models.schemas import (
	CommitItem,
	CommitListResponse,
	CreateIssueRequest,
	CreateIssueResponse,
	HealthResponse,
	IssueItem,
	IssueListResponse,
	RepoItem,
	RepoListResponse,
)
from app.services.github_services import GitHubService

router = APIRouter(prefix="/github", tags=["GitHub Connector"])
service = GitHubService()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
	return HealthResponse(status="ok", message="GitHub Cloud Connector is running")


@router.get("/auth-check")
async def auth_check() -> dict:
	return await service.validate_auth()


@router.get("/repos", response_model=RepoListResponse)
async def get_repositories(
	owner: str = Query(..., min_length=1),
	owner_type: str = Query("user", pattern="^(user|org)$"),
) -> RepoListResponse:
	repos = await service.fetch_repositories(owner=owner, owner_type=owner_type)
	parsed_repos = [
		RepoItem(
			id=repo["id"],
			name=repo["name"],
			full_name=repo["full_name"],
			private=repo["private"],
			html_url=repo["html_url"],
			description=repo.get("description"),
		)
		for repo in repos
	]
	return RepoListResponse(owner=owner, repos=parsed_repos)


@router.post("/create-issue", response_model=CreateIssueResponse)
async def create_issue(payload: CreateIssueRequest) -> CreateIssueResponse:
	issue = await service.create_issue(
		owner=payload.owner,
		repo=payload.repo,
		title=payload.title,
		body=payload.body,
		labels=payload.labels,
		assignees=payload.assignees,
	)

	parsed_issue = IssueItem(
		id=issue["id"],
		number=issue["number"],
		title=issue["title"],
		state=issue["state"],
		html_url=issue["html_url"],
		created_at=issue["created_at"],
		updated_at=issue["updated_at"],
		user_login=issue["user"]["login"],
	)
	return CreateIssueResponse(owner=payload.owner, repo=payload.repo, issue=parsed_issue)


@router.get("/list-issues", response_model=IssueListResponse)
async def list_issues(
	owner: str = Query(..., min_length=1),
	repo: str = Query(..., min_length=1),
	state: str = Query("open", pattern="^(open|closed|all)$"),
) -> IssueListResponse:
	issues = await service.list_issues(owner=owner, repo=repo, state=state)

	# Pull requests are also returned by GitHub issues API; exclude them for clarity.
	parsed_issues = [
		IssueItem(
			id=issue["id"],
			number=issue["number"],
			title=issue["title"],
			state=issue["state"],
			html_url=issue["html_url"],
			created_at=issue["created_at"],
			updated_at=issue["updated_at"],
			user_login=issue["user"]["login"],
		)
		for issue in issues
		if "pull_request" not in issue
	]

	return IssueListResponse(owner=owner, repo=repo, state=state, issues=parsed_issues)


@router.get("/commits", response_model=CommitListResponse)
async def list_commits(
	owner: str = Query(..., min_length=1),
	repo: str = Query(..., min_length=1),
	branch: str | None = Query(default=None),
) -> CommitListResponse:
	commits = await service.list_commits(owner=owner, repo=repo, branch=branch)

	parsed_commits = [
		CommitItem(
			sha=commit["sha"],
			html_url=commit["html_url"],
			message=commit["commit"]["message"],
			author_name=(commit.get("commit") or {}).get("author", {}).get("name"),
			author_date=(commit.get("commit") or {}).get("author", {}).get("date"),
		)
		for commit in commits
	]

	return CommitListResponse(owner=owner, repo=repo, branch=branch, commits=parsed_commits)
