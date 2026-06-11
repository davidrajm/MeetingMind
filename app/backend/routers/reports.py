from typing import List, Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse, Response
from pydantic import BaseModel, Field

from core import paths
from services.indexing import IndexModelMismatch

router = APIRouter(prefix="/api", tags=["reports"])


class DateRange(BaseModel):
    date_from: Optional[str] = None
    date_to: Optional[str] = None


class ReportRequest(BaseModel):
    topic: str = Field(min_length=2)
    folder_slugs: List[str] = Field(min_length=1)
    date_range: Optional[DateRange] = None
    themes: Optional[List[str]] = None


class ChatExportRequest(BaseModel):
    messages: List[dict]
    format: str = "md"


@router.post("/report")
def generate_report(body: ReportRequest) -> dict:
    dr = None
    if body.date_range and (body.date_range.date_from or body.date_range.date_to):
        dr = (body.date_range.date_from, body.date_range.date_to)
    from services.report import build_report
    try:
        result = build_report(body.topic, body.folder_slugs, dr, body.themes)
    except IndexModelMismatch as exc:
        raise HTTPException(409, detail={"message": str(exc), "rebuild_required": True})
    except ValueError as exc:
        raise HTTPException(404, str(exc))
    return {"report_md": result.report_md, "report_id": result.report_id,
            "report_path": str(result.report_path), "sources": result.sources}


@router.get("/reports")
def list_reports() -> List[dict]:
    if not paths.REPORTS_DIR.exists():
        return []
    out = []
    for p in sorted(paths.REPORTS_DIR.glob("*.md"), reverse=True):
        out.append({"report_id": p.stem, "filename": p.name,
                    "created_at": p.stat().st_mtime,
                    "title": p.read_text().splitlines()[0].lstrip("# ").strip()
                    if p.stat().st_size else p.stem})
    return out


@router.get("/reports/{report_id}")
def download_report(report_id: str, format: str = "md"):
    p = paths.REPORTS_DIR / f"{report_id}.md"
    if not p.exists() or "/" in report_id or ".." in report_id:
        raise HTTPException(404, "Report not found")
    md = p.read_text()
    if format == "md":
        return PlainTextResponse(md, media_type="text/markdown", headers={
            "Content-Disposition": f'attachment; filename="{report_id}.md"'})
    if format == "pdf":
        from services.report import markdown_to_pdf
        try:
            pdf = markdown_to_pdf(md)
        except RuntimeError as exc:
            raise HTTPException(501, str(exc))
        return Response(pdf, media_type="application/pdf", headers={
            "Content-Disposition": f'attachment; filename="{report_id}.pdf"'})
    raise HTTPException(422, "format must be md or pdf")


@router.post("/export/chat")
def export_chat(body: ChatExportRequest):
    lines = []
    for m in body.messages:
        who = "You" if m.get("role") == "user" else "MeetingMind"
        lines.append(f"## {who}\n\n{m.get('text', '')}\n")
    md = "# MeetingMind Chat Export\n\n" + "\n".join(lines)
    if body.format == "pdf":
        from services.report import markdown_to_pdf
        try:
            pdf = markdown_to_pdf(md)
        except RuntimeError as exc:
            raise HTTPException(501, str(exc))
        return Response(pdf, media_type="application/pdf", headers={
            "Content-Disposition": 'attachment; filename="chat-export.pdf"'})
    return PlainTextResponse(md, media_type="text/markdown", headers={
        "Content-Disposition": 'attachment; filename="chat-export.md"'})
