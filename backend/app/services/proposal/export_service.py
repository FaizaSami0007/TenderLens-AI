"""Private, XML-escaped OOXML (.docx) proposal exporter with integrity disclaimers."""

import io
import re
import uuid
import zipfile
from datetime import UTC, datetime
from xml.sax.saxutils import escape

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.proposal_section import ProposalSection
from app.services.company_service import get_company_for_tenant
from app.services.proposal.drafting_service import ADVISORY_DISCLAIMER, ProposalService
from app.services.tenders.tender_service import get_tender_for_tenant

_CONTENT_TYPES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml"
    ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""

_RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1"
    Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"
    Target="word/document.xml"/>
</Relationships>"""


def _w_para(text: str, *, bold: bool = False) -> str:
    safe = escape(text)
    if bold:
        return (
            f"<w:p><w:r><w:rPr><w:b/></w:rPr>"
            f'<w:t xml:space="preserve">{safe}</w:t></w:r></w:p>'
        )
    return f"<w:p><w:r><w:t xml:space=\"preserve\">{safe}</w:t></w:r></w:p>"


def build_proposal_docx(
    db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID
) -> tuple[bytes, str]:
    """Build a valid OOXML .docx proposal document for an authorized company & tender."""
    tender = get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    company = get_company_for_tenant(db, company_id)
    sections = list(
        db.scalars(
            select(ProposalSection)
            .where(
                ProposalSection.tender_id == tender_id,
                ProposalSection.company_id == company_id,
            )
            .order_by(ProposalSection.order_index.asc())
        )
    )
    matrix = ProposalService.get_compliance_matrix(
        db, company_id=company_id, tender_id=tender_id
    )

    all_reviewed = bool(sections) and all(s.state == "Reviewed" for s in sections)
    draft_status = "Reviewed Draft" if all_reviewed else "Working Draft (Unreviewed Sections)"
    generated_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")

    paras: list[str] = [
        _w_para(f"TENDER PROPOSAL DRAFT: {tender.title}", bold=True),
        _w_para(
            f"Reference: {tender.reference_no or 'N/A'} | "
            f"Authority: {tender.authority} ({tender.jurisdiction})"
        ),
        _w_para(
            f"Company: {company.name} | Draft Status: {draft_status} | Generated: {generated_at}"
        ),
        _w_para(f"NOTICE: {ADVISORY_DISCLAIMER}", bold=True),
        _w_para(""),
    ]

    if not sections:
        paras.append(_w_para("No proposal sections have been initialized yet."))
    else:
        for sec in sections:
            paras.append(_w_para(f"{sec.title} [{sec.state}]", bold=True))
            for line in (sec.content or "[Empty section]").splitlines():
                paras.append(_w_para(line))
            if sec.missing_items_json:
                paras.append(
                    _w_para(
                        "Missing Information: " + "; ".join(str(m) for m in sec.missing_items_json)
                    )
                )
            paras.append(_w_para(""))

    if matrix:
        paras.append(_w_para("COMPLIANCE RESPONSE MATRIX", bold=True))
        for item in matrix:
            status_lbl = item["compliance_status"] or "Not Assessed"
            ev_lbl = ", ".join(item["linked_evidence_filenames"]) or "None linked"
            paras.append(
                _w_para(
                    f"[{item['category']}] (Page {item['page_no'] or 'N/A'}) | "
                    f"Compliance: {status_lbl} | Evidence: {ev_lbl}",
                    bold=True,
                )
            )
            paras.append(_w_para(f"Requirement: {item['requirement_text']}"))
            paras.append(
                _w_para(
                    f"Proposal Response ({item['review_state']}): "
                    f"{item['response_text'] or '[Response not drafted yet]'}"
                )
            )
            paras.append(_w_para(""))

    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{''.join(paras)}<w:sectPr/></w:body></w:document>"
    )

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", _CONTENT_TYPES_XML)
        zf.writestr("_rels/.rels", _RELS_XML)
        zf.writestr("word/document.xml", doc_xml)

    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", tender.title).strip("_")[:48] or "proposal"
    filename = f"{slug}_proposal_draft.docx"
    return buf.getvalue(), filename
