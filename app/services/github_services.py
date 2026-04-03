from __future__ import annotations

from typing import Any

import httpx
from fastapi import HTTPException, status

from app.utils.config import get_settings


class GitHubService:
	def __init__(self) -> None:
		settings = get_settings()
		self.base_url = settings.github_api_base_url.rstrip("/")
		self.timeout = settings.request_timeout_seconds
		self.headers = {
			"Accept": "application/vnd.github+json",
			"Authorization": f"Bearer {settings.github_pat}",
			"X-GitHub-Api-Version": "2022-11-28",
		}

	async def _request(
		self,
		method: str,
		path: str,
		*,
		params: dict[str, Any] | None = None,
		json: dict[str, Any] | None = None,
	) -> Any:
		url = f"{self.base_url}{path}"
		try:
			async with httpx.AsyncClient(timeout=self.timeout) as client:
				response = await client.request(
					method=method,
					url=url,
					headers=self.headers,
					params=params,
					json=json,
				)
		except httpx.TimeoutException as exc:
			raise HTTPException(
				status_code=status.HTTP_504_GATEWAY_TIMEOUT,
				detail="GitHub API request timed out",
			) from exc
		except httpx.HTTPError as exc:
			raise HTTPException(
				status_code=status.HTTP_502_BAD_GATEWAY,
				detail="Unable to reach GitHub API",
			) from exc

		if response.status_code >= 400:
			error_body: Any
			try:
				error_body = response.json()
			except ValueError:
				error_body = response.text

			raise HTTPException(
				status_code=response.status_code,
				detail={
					"detail": "GitHub API returned an error",
					"github_status": response.status_code,
					"github_error": error_body,
				},
			)

		if response.status_code == status.HTTP_204_NO_CONTENT or not response.text:
			return None

		return response.json()

	async def validate_auth(self) -> dict[str, Any]:
		return await self._request("GET", "/user")

	async def fetch_repositories(self, owner: str, owner_type: str = "user") -> list[dict[str, Any]]:
		owner_type = owner_type.lower()
		if owner_type not in {"user", "org"}:
			raise HTTPException(
				status_code=status.HTTP_400_BAD_REQUEST,
				detail="owner_type must be either 'user' or 'org'",
			)

		if owner_type == "org":
			path = f"/orgs/{owner}/repos"
		else:
			path = f"/users/{owner}/repos"

		repos = await self._request("GET", path, params={"per_page": 100, "sort": "updated"})
		if not isinstance(repos, list):
			raise HTTPException(
				status_code=status.HTTP_502_BAD_GATEWAY,
				detail="Unexpected response format from GitHub for repositories",
			)
		return repos

	async def create_issue(
		self,
		owner: str,
		repo: str,
		title: str,
		body: str | None,
		labels: list[str],
		assignees: list[str],
	) -> dict[str, Any]:
		payload: dict[str, Any] = {
			"title": title,
			"body": body,
			"labels": labels,
			"assignees": assignees,
		}
		return await self._request("POST", f"/repos/{owner}/{repo}/issues", json=payload)

	async def list_issues(
		self,
		owner: str,
		repo: str,
		state: str = "open",
	) -> list[dict[str, Any]]:
		issues = await self._request(
			"GET",
			f"/repos/{owner}/{repo}/issues",
			params={"state": state, "per_page": 100},
		)
		if not isinstance(issues, list):
			raise HTTPException(
				status_code=status.HTTP_502_BAD_GATEWAY,
				detail="Unexpected response format from GitHub for issues",
			)
		return issues

	async def list_commits(
		self,
		owner: str,
		repo: str,
		branch: str | None = None,
	) -> list[dict[str, Any]]:
		params: dict[str, Any] = {"per_page": 100}
		if branch:
			params["sha"] = branch

		commits = await self._request("GET", f"/repos/{owner}/{repo}/commits", params=params)
		if not isinstance(commits, list):
			raise HTTPException(
				status_code=status.HTTP_502_BAD_GATEWAY,
				detail="Unexpected response format from GitHub for commits",
			)
		return commits
