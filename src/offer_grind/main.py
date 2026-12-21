import uvicorn

from offer_grind.auth.middleware import BearerAuthMiddleware
from offer_grind.config import load_settings
from offer_grind.database import create_database_engine, create_session_factory
from offer_grind.http.downloads import CVDownloadMiddleware
from offer_grind.mcp.server import create_mcp_server
from offer_grind.services.auth_service import AuthService
from offer_grind.services.cv_download_store import InMemoryCVDownloadStore
from offer_grind.services.cv_service import CVService
from offer_grind.services.experience_service import ExperienceService
from offer_grind.services.profile_service import ProfileService
from offer_grind.services.story_service import StoryService


def main() -> None:
    settings = load_settings()
    engine = create_database_engine(settings)
    try:
        session_factory = create_session_factory(engine)
        auth_service = AuthService(session_factory)
        experience_service = ExperienceService(session_factory)
        story_service = StoryService(session_factory)
        profile_service = ProfileService(session_factory)
        download_store = InMemoryCVDownloadStore(
            ttl_seconds=settings.cv_download_ttl_seconds,
        )
        cv_service = CVService(
            download_store=download_store,
            public_base_url=settings.resolved_public_base_url,
        )
        server = create_mcp_server(
            experience_service,
            story_service,
            profile_service,
            cv_service,
        )
        authenticated_mcp_app = BearerAuthMiddleware(
            server.streamable_http_app(host=settings.mcp_host),
            auth_service,
        )
        app = CVDownloadMiddleware(authenticated_mcp_app, download_store)
        uvicorn.run(
            app,
            host=settings.mcp_host,
            port=settings.mcp_port,
        )
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
