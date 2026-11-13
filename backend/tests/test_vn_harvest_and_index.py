"""Offline unit tests for SQLite FTS5 Vietnamese index and OAI-PMH 2.0 harvester."""

from pathlib import Path
from typing import Dict

import httpx

from backend.app.core.text_utils import fold_diacritics, normalize_doi
from backend.app.db.vn_index_store import VNIndexRecord, VNIndexStore
from backend.app.modules.validator.oai_pmh_harvester import (
    OAIPMHHarvester,
    parse_oai_pmh_list_records,
)

FIXTURE_XML = Path(__file__).resolve().parent / "fixtures" / "oai_pmh_vjol_sample.xml"


def test_vn_index_store_upsert_fts_and_doi_lookup(tmp_path):
    store = VNIndexStore(tmp_path / "vn_index.db")

    recs = [
        VNIndexRecord(
            oai_identifier="oai:vjol:1",
            source_repo="vjol",
            title="Ứng dụng mô hình Transformer trong phân loại văn bản quy phạm pháp luật tiếng Việt",
            alt_title="Applying Transformer Models for Vietnamese Legal Document Classification",
            authors=["Nguyễn Văn An", "Trần Thị Bích Ngọc"],
            year=2024,
            doi="https://doi.org/10.31276/VJST.66(9).12-19",
            journal="Tạp chí Khoa học và Công nghệ Việt Nam",
            abstract="Nghiên cứu đề xuất phương pháp phân loại văn bản pháp luật bằng PhoBERT.",
            url="https://vjol.info.vn/index.php/jst/article/view/41021",
        ),
        VNIndexRecord(
            oai_identifier="oai:vjol:2",
            source_repo="vjol",
            title="Đánh giá tác động chuyển đổi số tại Đồng bằng sông Cửu Long",
            authors=["Lê Hoàng Minh", "Đặng Thu Hà"],
            year=2023,
            journal="Tạp chí Giáo dục",
            abstract="Khảo sát 420 giảng viên đại học.",
            url="https://vjol.info.vn/index.php/vje/article/view/41022",
        ),
    ]
    assert store.upsert_records(recs) == 2
    assert store.count_records() == 2

    # Normalized DOI lookup
    doi_hit = store.lookup_by_doi("DOI: 10.31276/vjst.66(9).12-19")
    assert doi_hit is not None
    assert doi_hit["oai_identifier"] == "oai:vjol:1"
    assert doi_hit["authors"] == ["Nguyễn Văn An", "Trần Thị Bích Ngọc"]

    # Search WITH diacritics (including Đ/đ)
    hits_diacritics = store.search_fts(
        title="Đánh giá tác động chuyển đổi số Đồng bằng sông Cửu Long",
        authors=["Lê Hoàng Minh"],
    )
    assert hits_diacritics and hits_diacritics[0]["oai_identifier"] == "oai:vjol:2"

    # Search WITHOUT diacritics (unaccented query matching accented record)
    hits_unaccented = store.search_fts(
        title="Danh gia tac dong chuyen doi so Dong bang song Cuu Long",
        authors=["Dang Thu Ha"],
    )
    assert hits_unaccented and hits_unaccented[0]["oai_identifier"] == "oai:vjol:2"

    # Search via bilingual alt_title in English
    hits_bilingual = store.search_fts(
        title="Applying Transformer Models for Vietnamese Legal Document Classification",
    )
    assert hits_bilingual and hits_bilingual[0]["oai_identifier"] == "oai:vjol:1"

    # Delete tombstone removes both base row and FTS row cleanly
    assert store.delete_records(["oai:vjol:2"]) == 1
    assert store.count_records() == 1
    assert store.search_fts(title="chuyển đổi số Đồng bằng sông Cửu Long") == []


def test_parse_oai_pmh_fixture_extracts_bilingual_doi_and_tombstone():
    xml_text = FIXTURE_XML.read_text(encoding="utf-8")
    page = parse_oai_pmh_list_records(xml_text, source_repo="vjol")

    assert len(page.records) == 2
    assert page.deleted_identifiers == ["oai:vjol.info.vn:article/99999"]
    assert page.resumption_token == "vjol_token_page_2"
    assert page.complete_list_size == 250

    rec1 = page.records[0]
    assert rec1.title.startswith("Ứng dụng mô hình Transformer")
    assert rec1.alt_title == "Applying Transformer Models for Vietnamese Legal Document Classification"
    assert rec1.authors == ["Nguyễn Văn An", "Trần Thị Bích Ngọc"]
    assert rec1.year == 2024
    assert rec1.doi == "10.31276/vjst.66(9).12-19"
    assert rec1.url == "https://vjol.info.vn/index.php/jst/article/view/41021"
    assert "<p>" not in rec1.abstract
    assert rec1.journal == "Tạp chí Khoa học và Công nghệ Việt Nam"

    rec2 = page.records[1]
    assert rec2.year == 2023
    assert rec2.doi == ""


def test_harvester_pagination_limit_and_resume(tmp_path):
    store = VNIndexStore(tmp_path / "vn_index.db")
    # Seed tombstone row that page 1 should delete
    store.upsert_records([
        VNIndexRecord(
            oai_identifier="oai:vjol.info.vn:article/99999",
            source_repo="vjol",
            title="Old Withdrawn Paper",
        )
    ])

    page1_xml = FIXTURE_XML.read_text(encoding="utf-8")
    page2_xml = """<?xml version="1.0" encoding="UTF-8"?>
<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">
  <ListRecords>
    <record>
      <header>
        <identifier>oai:vjol.info.vn:article/41023</identifier>
        <datestamp>2025-05-17T08:00:00Z</datestamp>
      </header>
      <metadata>
        <oai_dc:dc xmlns:oai_dc="http://www.openarchives.org/OAI/2.0/oai_dc/"
                   xmlns:dc="http://purl.org/dc/elements/1.1/">
          <dc:title xml:lang="vi">Phân tích mạng nơ-ron đồ thị cho phát hiện bất thường</dc:title>
          <dc:creator>Phạm Minh Tuấn</dc:creator>
          <dc:date>2025</dc:date>
        </oai_dc:dc>
      </metadata>
    </record>
  </ListRecords>
</OAI-PMH>"""

    seen_params: list[Dict[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        params = dict(request.url.params)
        seen_params.append(params)
        if params.get("resumptionToken") == "vjol_token_page_2":
            return httpx.Response(200, text=page2_xml)
        if params.get("verb") == "Identify":
            return httpx.Response(
                200,
                text='<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><Identify><repositoryName>VJOL</repositoryName></Identify></OAI-PMH>',
            )
        return httpx.Response(200, text=page1_xml)

    client = httpx.Client(transport=httpx.MockTransport(handler))
    harvester = OAIPMHHarvester(store=store, delay_sec=0.0, http_client=client, sleep_fn=lambda _: None)

    ok, name = harvester.probe_identify("https://vjol.info.vn/index.php/index/oai")
    assert ok and name == "VJOL"

    # First run capped at 2 records -> stops at page 1, keeps token for resume
    s1 = harvester.harvest_repository("vjol", "https://vjol.info.vn/index.php/index/oai", limit=2)
    assert s1.status == "limit_reached"
    assert s1.upserted == 2
    assert s1.deleted == 1
    assert s1.next_resumption_token == "vjol_token_page_2"

    # Resume -> fetches page 2 using stored resumptionToken
    s2 = harvester.harvest_repository("vjol", "https://vjol.info.vn/index.php/index/oai", limit=5, resume=True)
    assert s2.status == "completed"
    assert s2.resumed_from_token is True
    assert s2.upserted == 1
    assert store.count_records("vjol") == 3
    assert seen_params[-1].get("resumptionToken") == "vjol_token_page_2"

    assert fold_diacritics("Đặng Thị Ngọc Ánh") == "Dang Thi Ngoc Anh"
    assert normalize_doi("https://doi.org/10.31276/VJST.66(9).12-19.") == "10.31276/vjst.66(9).12-19"


def test_parse_oai_pmh_sanitizes_control_chars_and_bare_ampersands():
    from backend.app.modules.validator.oai_pmh_harvester import parse_oai_pmh_list_records

    dirty_xml = """<?xml version="1.0" encoding="UTF-8"?>
<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"
         xmlns:dc="http://purl.org/dc/elements/1.1/"
         xmlns:oai_dc="http://www.openarchives.org/OAI/2.0/oai_dc/">
  <ListRecords>
    <record>
      <header>
        <identifier>oai:vjol.info.vn:article/999</identifier>
        <datestamp>2024-09-01</datestamp>
      </header>
      <metadata>
        <oai_dc:dc>
          <dc:title>Nghiên cứu AI &amp; Học sâu\x0b tại Việt Nam\x0c</dc:title>
          <dc:description>Phần tích D&D với chuỗi ký tự lỗi &#8; và R&D.</dc:description>
          <dc:creator>Nguyễn Văn Bình</dc:creator>
          <dc:date>2024</dc:date>
        </oai_dc:dc>
      </metadata>
    </record>
  </ListRecords>
</OAI-PMH>"""
    page = parse_oai_pmh_list_records(dirty_xml, source_repo="vjol")
    assert len(page.records) == 1
    assert page.records[0].title == "Nghiên cứu AI & Học sâu tại Việt Nam"
    assert "R&D" in page.records[0].abstract

