from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
	status: str
	message: str


class RepoItem(BaseModel):
	id: int
	name: str
	full_name: str
	private: bool
	html_url: str
	description: str | None = None


class RepoListResponse(BaseModel):
	owner: str
	repos: list[RepoItem]


class CreateIssueRequest(BaseModel):
	owner: str = Field(..., min_length=1)
	repo: str = Field(..., min_length=1)
	title: str = Field(..., min_length=1, max_length=256)
	body: str | None = None
	labels: list[str] = Field(default_factory=list)
	assignees: list[str] = Field(default_factory=list)


class IssueItem(BaseModel):
	id: int
	number: int
	title: str
	state: str
	html_url: str
	created_at: datetime
	updated_at: datetime
	user_login: str


class IssueListResponse(BaseModel):
	owner: str
	repo: str
	state: str
	issues: list[IssueItem]


class CreateIssueResponse(BaseModel):
	owner: str
	repo: str
	issue: IssueItem


class CommitItem(BaseModel):
	sha: str
	html_url: str
	message: str
	author_name: str | None = None
	author_date: datetime | None = None


class CommitListResponse(BaseModel):
	owner: str
	repo: str
	branch: str | None = None
	commits: list[CommitItem]


class GitHubErrorResponse(BaseModel):
	detail: str
	github_status: int | None = None
	github_error: Any | None = None
