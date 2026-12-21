from mcp.server import MCPServer

from offer_grind.auth.context import get_required_user_id
from offer_grind.schemas.cv import CVDocument, GeneratedCVResponse
from offer_grind.services.cv_service import CVService


def register_cv_handlers(
    server: MCPServer,
    cv_service: CVService,
) -> None:
    @server.tool()
    def generate_cv_pdf(
        cv: CVDocument,
        filename: str | None = None,
    ) -> GeneratedCVResponse:
        """Render a validated, reviewed CVDocument into an ATS-friendly PDF
        and return a short-lived download URL."""
        get_required_user_id()
        return cv_service.generate_pdf(cv, filename=filename)
