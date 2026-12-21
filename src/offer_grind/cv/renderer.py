from importlib.resources import files

import typst

from offer_grind.schemas.cv import CVDocument


def render_cv_pdf(cv: CVDocument) -> bytes:
    """Compile a validated CVDocument into an ATS-friendly PDF using Typst."""
    template_bytes = files("offer_grind.cv").joinpath("template.typ").read_bytes()
    try:
        return typst.compile(
            template_bytes,
            output=None,
            sys_inputs={"cv": cv.model_dump_json()},
            pdf_tags=True,
        )
    except typst.TypstError as exc:
        raise RuntimeError(f"Failed to render CV PDF: {exc.message}") from exc
