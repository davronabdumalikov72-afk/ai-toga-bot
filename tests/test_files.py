import io

import pytest

from files import (
    FileError, classify, extract_csv_text, extract_excel_text, extract_pdf_text,
    extract_text, MAX_ROWS,
)


def make_xlsx(rows_per_sheet):
    from openpyxl import Workbook
    wb = Workbook()
    wb.remove(wb.active)
    for name, rows in rows_per_sheet.items():
        ws = wb.create_sheet(name)
        for r in rows:
            ws.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def make_pdf(lines):
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    y = 800
    for line in lines:
        c.drawString(72, y, line)
        y -= 20
    c.save()
    return buf.getvalue()


def test_excel_basic():
    data = make_xlsx({"Sotuv": [["Mahsulot", "Narx"], ["Olma", 1200], ["Anor", None]]})
    t = extract_excel_text(data)
    assert "## Varaq: Sotuv" in t
    assert "Mahsulot | Narx" in t
    assert "Olma | 1200" in t


def test_excel_row_limit():
    data = make_xlsx({"A": [[i] for i in range(MAX_ROWS + 50)]})
    t = extract_excel_text(data)
    assert "faqat dastlabki" in t
    assert str(MAX_ROWS + 10) not in t


def test_excel_empty_and_garbage():
    with pytest.raises(FileError):
        extract_excel_text(make_xlsx({"A": []}))
    with pytest.raises(FileError):
        extract_excel_text(b"bu excel emas")


def test_pdf_text():
    t = extract_pdf_text(make_pdf(["Salom dunyo", "Ikkinchi qator"]))
    assert "Salom dunyo" in t


def test_pdf_garbage_and_empty():
    with pytest.raises(FileError):
        extract_pdf_text(b"%PDF-1.4 buzilgan")
    with pytest.raises(FileError):
        extract_pdf_text(make_pdf([]))  # matnsiz sahifa


def test_csv_delimiters_and_encoding():
    assert "a | b" in extract_csv_text(b"a;b\n1;2\n")
    assert "salom | 1" in extract_csv_text("salom,1\n".encode("cp1251"))


def test_classify():
    assert classify("x.PDF", None) == "pdf"
    assert classify("x.xlsx", None) == "excel"
    assert classify("x.csv", None) == "csv"
    assert classify("rasm", "image/png") == "image"
    assert classify("x.docx", None) is None
    assert classify("x.xls", None) is None


def test_extract_text_unknown_kind():
    with pytest.raises(FileError):
        extract_text("docx", b"")
