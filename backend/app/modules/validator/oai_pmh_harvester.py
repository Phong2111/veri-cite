"""OAI-PMH 2.0 XML parser & incremental harvester for VJOL and Vietnamese repositories.

Supports OJS / DSpace OAI-PMH endpoints (`ListRecords`, `Identify`,
`resumptionToken` checkpointing, bilingual `<dc:title>` extraction, DOI + URL
parsing from `<dc:identifier>`, and deleted tombstone cleanup).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import html
import re
import time
from typing import Callable, Dict, List, Optional, Tuple
import xml.etree.ElementTree as ET

import httpx

from backend.app.core.logging import get_logger
from backend.app.core.text_utils import has_vietnamese_diacritics, normalize_doi
from backend.app.db.vn_index_store import VNIndexRecord, VNIndexStore

logger = get_logger(__name__)

_OAI_NS = "http://www.openarchives.org/OAI/2.0/"
_DC_NS = "http://purl.org/dc/elements/1.1/"
_XML_LANG_ATTR = "{http://www.w3.org/XML/1998/namespace}lang"

_YEAR_RE = re.compile(r"\b(19\d{2}|20\d{2})\b")
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_INVALID_XML_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_XML_CHARREF_RE = re.compile(r"&#(x?[0-9a-fA-F]+);")
_BARE_AMP_RE = re.compile(r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)")


def _clean_xml_charref(match: re.Match[str]) -> str:
    raw = match.group(1)
    try:
        cp = int(raw[1:], 16) if raw.lower().startswith("x") else int(raw, 10)
    except ValueError:
        return ""
    if cp in (0x09, 0x0A, 0x0D) or (0x20 <= cp <= 0xD7FF) or (0xE000 <= cp <= 0xFFFD) or (0x10000 <= cp <= 0x10FFFF):
        return match.group(0)
    return ""


def _sanitize_xml(xml_text: str) -> str:
    """Strip XML 1.0 illegal control characters/numeric refs and escape bare '&'."""
    cleaned = _INVALID_XML_CTRL_RE.sub("", xml_text)
    cleaned = _XML_CHARREF_RE.sub(_clean_xml_charref, cleaned)
    cleaned = _BARE_AMP_RE.sub("&amp;", cleaned)
    return cleaned


class OAIPMHProtocolError(RuntimeError):
    """Raised when OAI-PMH server returns a non-recoverable protocol error."""

    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(f"OAI-PMH error [{code}]: {message}")


@dataclass
class OAIPMHPage:
    """Single parsed OAI-PMH ListRecords response page."""

    records: List[VNIndexRecord] = field(default_factory=list)
    deleted_identifiers: List[str] = field(default_factory=list)
    resumption_token: str = ""
    complete_list_size: Optional[int] = None


@dataclass
class HarvestSummary:
    """Result metrics for one repository harvest execution."""

    source_repo: str
    base_url: str
    pages_fetched: int = 0
    upserted: int = 0
    deleted: int = 0
    with_doi: int = 0
    resumed_from_token: bool = False
    next_resumption_token: str = ""
    status: str = "completed"
    error: str = ""


def _strip_html(raw: str) -> str:
    if not raw:
        return ""
    unescaped = html.unescape(raw)
    cleaned = _HTML_TAG_RE.sub(" ", unescaped)
    return re.sub(r"\s+", " ", cleaned).strip()


def _parse_year(values: List[str], fallback_datestamp: str = "") -> Optional[int]:
    for val in list(values) + [fallback_datestamp]:
        if not val:
            continue
        m = _YEAR_RE.search(val)
        if m:
            yr = int(m.group(1))
            if 1900 <= yr <= 2100:
                return yr
    return None


def _pick_bilingual_titles(title_elems: List[ET.Element]) -> Tuple[str, str]:
    """Select primary title (preferring Vietnamese) and secondary alt_title."""
    candidates: List[Tuple[str, str]] = []
    seen = set()
    for elem in title_elems:
        text = _strip_html(elem.text or "")
        if not text:
            continue
        key = text.casefold()
        if key in seen:
            continue
        seen.add(key)
        lang = (elem.attrib.get(_XML_LANG_ATTR) or "").strip().lower()
        candidates.append((lang, text))

    if not candidates:
        return "", ""

    primary_idx = 0
    for idx, (lang, text) in enumerate(candidates):
        if lang.startswith("vi") or has_vietnamese_diacritics(text):
            primary_idx = idx
            break

    primary = candidates[primary_idx][1]
    alt_parts = [text for idx, (_, text) in enumerate(candidates) if idx != primary_idx]
    return primary, " | ".join(alt_parts)


def parse_oai_pmh_list_records(xml_text: str, source_repo: str) -> OAIPMHPage:
    """Parse an OAI-PMH ListRecords XML payload into VNIndexRecord items."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        try:
            root = ET.fromstring(_sanitize_xml(xml_text))
        except ET.ParseError as exc:
            raise OAIPMHProtocolError("xmlParseError", f"Invalid XML payload: {exc}") from exc

    err_elem = root.find(f"{{{_OAI_NS}}}error")
    if err_elem is not None:
        code = err_elem.attrib.get("code", "unknown")
        msg = (err_elem.text or "").strip()
        if code == "noRecordsMatch":
            return OAIPMHPage()
        raise OAIPMHProtocolError(code, msg)

    list_records = root.find(f"{{{_OAI_NS}}}ListRecords")
    if list_records is None:
        return OAIPMHPage()

    page = OAIPMHPage()
    for rec_elem in list_records.findall(f"{{{_OAI_NS}}}record"):
        header = rec_elem.find(f"{{{_OAI_NS}}}header")
        if header is None:
            continue
        ident_el = header.find(f"{{{_OAI_NS}}}identifier")
        oai_id = (ident_el.text or "").strip() if ident_el is not None else ""
        if not oai_id:
            continue

        if header.attrib.get("status", "").lower() == "deleted":
            page.deleted_identifiers.append(oai_id)
            continue

        datestamp_el = header.find(f"{{{_OAI_NS}}}datestamp")
        datestamp = (datestamp_el.text or "").strip() if datestamp_el is not None else ""
        set_specs = [
            (s.text or "").strip()
            for s in header.findall(f"{{{_OAI_NS}}}setSpec")
            if s.text and s.text.strip()
        ]

        dc_elem = rec_elem.find(f"{{{_OAI_NS}}}metadata/{{http://www.openarchives.org/OAI/2.0/oai_dc/}}dc")
        if dc_elem is None:
            # Fallback if DC elements are placed cleanly under metadata child
            meta_el = rec_elem.find(f"{{{_OAI_NS}}}metadata")
            if meta_el is not None and len(meta_el):
                dc_elem = meta_el[0]
        if dc_elem is None:
            continue

        title_elems = dc_elem.findall(f"{{{_DC_NS}}}title")
        primary_title, alt_title = _pick_bilingual_titles(title_elems)
        if not primary_title:
            continue

        raw_creators = [
            _strip_html(el.text or "")
            for el in dc_elem.findall(f"{{{_DC_NS}}}creator")
            if _strip_html(el.text or "")
        ]
        creators = list(dict.fromkeys(raw_creators))
        descriptions = [
            _strip_html(el.text or "")
            for el in dc_elem.findall(f"{{{_DC_NS}}}description")
            if _strip_html(el.text or "")
        ]
        abstract = max(descriptions, key=len) if descriptions else ""

        sources = [
            _strip_html(el.text or "")
            for el in dc_elem.findall(f"{{{_DC_NS}}}source")
            if _strip_html(el.text or "")
        ]
        journal = sources[0].split(";")[0].strip() if sources else ""

        dates = [
            (el.text or "").strip()
            for el in dc_elem.findall(f"{{{_DC_NS}}}date")
            if el.text and el.text.strip()
        ]
        year = _parse_year(dates, fallback_datestamp=datestamp)

        langs = [
            (el.text or "").strip().lower()
            for el in dc_elem.findall(f"{{{_DC_NS}}}language")
            if el.text and el.text.strip()
        ]

        doi = ""
        portal_url = ""
        fallback_url = ""
        for id_el in dc_elem.findall(f"{{{_DC_NS}}}identifier"):
            val = (id_el.text or "").strip()
            if not val:
                continue
            extracted_doi = normalize_doi(val)
            if extracted_doi and not doi:
                doi = extracted_doi
            if val.startswith(("http://", "https://")):
                if "doi.org/" in val.lower():
                    fallback_url = fallback_url or val
                elif not portal_url:
                    portal_url = val
        final_url = portal_url or fallback_url

        page.records.append(
            VNIndexRecord(
                oai_identifier=oai_id,
                source_repo=source_repo,
                title=primary_title,
                alt_title=alt_title,
                authors=creators,
                year=year,
                doi=doi,
                journal=journal,
                abstract=abstract,
                url=final_url,
                language=",".join(dict.fromkeys(langs)),
                datestamp=datestamp,
                set_spec=",".join(set_specs),
            )
        )

    token_el = list_records.find(f"{{{_OAI_NS}}}resumptionToken")
    if token_el is not None:
        page.resumption_token = (token_el.text or "").strip()
        size_raw = token_el.attrib.get("completeListSize")
        if size_raw and size_raw.isdigit():
            page.complete_list_size = int(size_raw)

    return page


class OAIPMHHarvester:
    """Polite, resumable OAI-PMH 2.0 client syncing repositories into VNIndexStore."""

    def __init__(
        self,
        store: Optional[VNIndexStore] = None,
        timeout: float = 20.0,
        delay_sec: float = 0.5,
        max_retries: int = 3,
        http_client: Optional[httpx.Client] = None,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        self.store = store
        self.timeout = timeout
        self.delay_sec = delay_sec
        self.max_retries = max_retries
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(
            timeout=timeout,
            follow_redirects=True,
            headers={"User-Agent": "VeriCite-VN-Harvester/1.0 (+research@vericite.org)"},
        )
        self._sleep = sleep_fn

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def _get_with_retry(self, url: str, params: Dict[str, str]) -> str:
        last_exc: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 1):
            try:
                resp = self._client.get(url, params=params)
                if resp.status_code in (429, 503):
                    retry_after = resp.headers.get("Retry-After", "")
                    wait_sec = float(retry_after) if retry_after.isdigit() else (1.5 * attempt)
                    logger.warning("OAI-PMH %s rate-limited (%s), sleeping %.1fs", url, resp.status_code, wait_sec)
                    self._sleep(min(wait_sec, 15.0))
                    continue
                resp.raise_for_status()
                return resp.text
            except (httpx.RequestError, httpx.HTTPStatusError) as exc:
                last_exc = exc
                if attempt < self.max_retries:
                    self._sleep(0.8 * attempt)
        raise RuntimeError(f"Failed GET {url} after {self.max_retries} attempts: {last_exc}")

    def probe_identify(self, base_url: str) -> Tuple[bool, str]:
        """Check whether an OAI-PMH host responds cleanly to Identify."""
        try:
            xml_text = self._get_with_retry(base_url, {"verb": "Identify"})
            root = ET.fromstring(xml_text)
            ident = root.find(f"{{{_OAI_NS}}}Identify")
            if ident is None:
                return False, "Missing <Identify> element"
            repo_name = ident.findtext(f"{{{_OAI_NS}}}repositoryName", default="unknown").strip()
            return True, repo_name
        except Exception as exc:
            return False, str(exc)

    def harvest_repository(
        self,
        source_repo: str,
        base_url: str,
        *,
        limit: Optional[int] = None,
        from_date: Optional[str] = None,
        until_date: Optional[str] = None,
        resume: bool = True,
        dry_run: bool = False,
    ) -> HarvestSummary:
        """Harvest OAI-PMH records up to optional limit, saving checkpoints per page."""
        summary = HarvestSummary(source_repo=source_repo, base_url=base_url)
        if not dry_run and self.store is None:
            raise ValueError("VNIndexStore is required when dry_run=False")

        token = ""
        effective_from = from_date or ""
        if resume and not from_date:
            state = self.store.get_harvest_state(source_repo)
            if state:
                if state.get("resumption_token"):
                    token = state["resumption_token"]
                    summary.resumed_from_token = True
                elif state.get("last_datestamp"):
                    effective_from = state["last_datestamp"]

        max_datestamp = effective_from
        while True:
            if limit is not None and (summary.upserted >= limit):
                summary.status = "limit_reached"
                break

            params: Dict[str, str]
            if token:
                params = {"verb": "ListRecords", "resumptionToken": token}
            else:
                params = {"verb": "ListRecords", "metadataPrefix": "oai_dc"}
                if effective_from:
                    params["from"] = effective_from
                if until_date:
                    params["until"] = until_date

            try:
                xml_text = self._get_with_retry(base_url, params)
                page = parse_oai_pmh_list_records(xml_text, source_repo=source_repo)
            except Exception as exc:
                summary.status = "error"
                summary.error = str(exc)
                if not dry_run:
                    self.store.update_harvest_state(
                        source_repo=source_repo,
                        oai_base_url=base_url,
                        last_datestamp=max_datestamp,
                        resumption_token=token,
                        last_status="error",
                        last_error=summary.error,
                    )
                break

            summary.pages_fetched += 1

            records_to_save = page.records
            hit_cap = False
            if limit is not None:
                remaining = max(0, limit - summary.upserted)
                if len(records_to_save) > remaining:
                    records_to_save = records_to_save[:remaining]
                    hit_cap = True

            if not dry_run:
                if page.deleted_identifiers:
                    summary.deleted += self.store.delete_records(page.deleted_identifiers)
                if records_to_save:
                    summary.upserted += self.store.upsert_records(records_to_save)
            else:
                summary.upserted += len(records_to_save)
                summary.deleted += len(page.deleted_identifiers)

            summary.with_doi += sum(1 for r in records_to_save if r.doi)
            for rec in records_to_save:
                if rec.datestamp and rec.datestamp > max_datestamp:
                    max_datestamp = rec.datestamp

            # Note: If capped mid-page, preserve the incoming token so --resume won't skip unsaved tail
            next_token = token if hit_cap else page.resumption_token
            summary.next_resumption_token = next_token

            if not dry_run:
                self.store.update_harvest_state(
                    source_repo=source_repo,
                    oai_base_url=base_url,
                    last_datestamp=max_datestamp,
                    resumption_token=next_token,
                    last_status="limit_reached" if hit_cap else ("partial" if next_token else "completed"),
                    last_error="",
                )

            if hit_cap or (limit is not None and summary.upserted >= limit):
                summary.status = "limit_reached"
                break

            if not next_token:
                summary.status = "completed"
                break

            token = next_token
            if self.delay_sec > 0:
                self._sleep(self.delay_sec)

        return summary
