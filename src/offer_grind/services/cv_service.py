import re
import unicodedata

from offer_grind.cv.renderer import render_cv_pdf
from offer_grind.schemas.cv import CVDocument, GeneratedCVResponse
from offer_grind.services.cv_download_store import CVDownloadStore

_NON_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _sanitize_filename(raw_name: str | None, fallback_full_name: str) -> str:
    base = (raw_name or "").strip()
    if base.lower().endswith(".pdf"):
        base = base[:-4]
    if not base:
        base = f"{fallback_full_name}-cv"
    normalized = (
        unicodedata.normalize("NFKD", base).encode("ascii", "ignore").decode("ascii")
    )
    slug = _NON_SLUG_RE.sub("-", normalized.lower()).strip("-")
    if not slug:
        slug = "cv"
    return f"{slug[:80]}.pdf"


class CVService:
    """Generates ATS-friendly CV PDFs and exposes short-lived download links."""

    def __init__(
        self,
        download_store: CVDownloadStore,
        public_base_url: str,
    ) -> None:
        self._download_store = download_store
        self._public_base_url = public_base_url.rstrip("/")

    def generate_pdf(
        self,
        cv: CVDocument,
        filename: str | None = None,
    ) -> GeneratedCVResponse:
        safe_filename = _sanitize_filename(filename, cv.header.full_name)
        pdf_bytes = render_cv_pdf(cv)
        token, expires_in_seconds = self._download_store.put(pdf_bytes, safe_filename)
        return GeneratedCVResponse(
            download_url=f"{self._public_base_url}/downloads/{token}",
            filename=safe_filename,
            expires_in_seconds=expires_in_seconds,
            size_bytes=len(pdf_bytes),
        )
