from fastapi import FastAPI

from app.routes.github_routes import router as github_router

app = FastAPI(
	title="GitHub Cloud Connector",
	description="A simple FastAPI connector for GitHub API integration using PAT auth.",
	version="1.0.0",
)

app.include_router(github_router)


@app.get("/")
async def root() -> dict[str, str]:
	return {
		"message": "GitHub Cloud Connector API is running. Visit /docs for Swagger UI.",
	}
