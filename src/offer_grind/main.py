from offer_grind.config import load_settings
from offer_grind.database import create_database_engine, create_session_factory
from offer_grind.mcp.server import create_mcp_server
from offer_grind.services.experience_service import ExperienceService
from offer_grind.services.story_service import StoryService


def main() -> None:
    settings = load_settings()
    engine = create_database_engine(settings)
    try:
        session_factory = create_session_factory(engine)
        experience_service = ExperienceService(session_factory)
        story_service = StoryService(session_factory)
        server = create_mcp_server(experience_service, story_service)
        server.run(
            transport="streamable-http",
            host=settings.mcp_host,
            port=settings.mcp_port,
        )
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
