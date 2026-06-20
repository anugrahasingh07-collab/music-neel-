"""Export recommendations to DOCX, Markdown, or JSON."""

import io
import json
from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.db.models import Recommendation, User

router = APIRouter()


@router.get("/recommendations")
async def export_recommendations(
    fmt: Literal["json", "markdown", "docx"] = Query("json"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = (
        select(Recommendation)
        .where(Recommendation.user_id == current_user.id, Recommendation.is_dismissed == False)  # noqa: E712
        .order_by(Recommendation.score.desc())
    )
    result = await db.execute(q)
    recs = result.scalars().all()

    if fmt == "json":
        return _export_json(recs)
    elif fmt == "markdown":
        return _export_markdown(recs, current_user.username)
    elif fmt == "docx":
        return await _export_docx(recs, current_user.username)


def _export_json(recs) -> Response:
    data = [
        {
            "track_title": r.track_title,
            "artist": r.artist_name,
            "album": r.album_name,
            "genre": r.genre,
            "recommendation_score": round(r.score, 4),
            "music_video_url": r.music_video_url,
            "date_added": r.date_added.isoformat() if r.date_added else None,
        }
        for r in recs
    ]
    return Response(
        content=json.dumps(data, indent=2, ensure_ascii=False),
        media_type="application/json",
        headers={"Content-Disposition": "attachment; filename=recommendations.json"},
    )


def _export_markdown(recs, username: str) -> Response:
    lines = [
        f"# Music Recommendations for {username}",
        f"_Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}_",
        "",
        "---",
        "",
    ]
    for i, r in enumerate(recs, 1):
        lines += [
            f"## {i}. {r.track_title}",
            f"- **Artist:** {r.artist_name}",
            f"- **Album:** {r.album_name or '—'}",
            f"- **Genre:** {r.genre or '—'}",
            f"- **Score:** {r.score:.2f}",
            f"- **Music Video:** {r.music_video_url or '—'}",
            f"- **Date Added:** {r.date_added.strftime('%Y-%m-%d') if r.date_added else '—'}",
            "",
        ]
    content = "\n".join(lines)
    return Response(
        content=content.encode("utf-8"),
        media_type="text/markdown",
        headers={"Content-Disposition": "attachment; filename=recommendations.md"},
    )


async def _export_docx(recs, username: str) -> StreamingResponse:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()

    # Title
    title = doc.add_heading(f"Music Recommendations for {username}", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = doc.add_paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()

    for i, r in enumerate(recs, 1):
        doc.add_heading(f"{i}. {r.track_title}", level=2)

        table = doc.add_table(rows=6, cols=2)
        table.style = "Table Grid"

        rows_data = [
            ("Artist", r.artist_name),
            ("Album", r.album_name or "—"),
            ("Genre", r.genre or "—"),
            ("Recommendation Score", f"{r.score:.2f}"),
            ("Music Video URL", r.music_video_url or "—"),
            ("Date Added", r.date_added.strftime("%Y-%m-%d") if r.date_added else "—"),
        ]
        for row_idx, (label, value) in enumerate(rows_data):
            row = table.rows[row_idx]
            row.cells[0].text = label
            row.cells[0].paragraphs[0].runs[0].bold = True
            row.cells[1].text = value

        doc.add_paragraph()

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)

    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": "attachment; filename=recommendations.docx"},
    )
