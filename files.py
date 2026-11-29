"""PDF, Excel va CSV fayllardan matn ajratib olish.

Hamma funksiya `bytes` oladi va matn qaytaradi. Noto'g'ri yoki qo'llab-
quvvatlanmaydigan fayl uchun `FileError` ko'tariladi (xabari foydalanuvchiga
ko'rsatish uchun mos).
"""
import csv
import io

MAX_CHARS = 12000          # AI ga yuboriladigan matn chegarasi
MAX_PDF_PAGES = 30
MAX_SHEETS = 5
MAX_ROWS = 200
MAX_COLS = 30

EXCEL_EXT = (".xlsx", ".xlsm")
IMAGE_MIMES = ("image/jpeg", "image/png", "image/webp", "image/gif")


class FileError(Exception):
    pass


def _truncate(text: str, limit: int = MAX_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + "\n...[matn qisqartirildi]"


def extract_pdf_text(data: bytes) -> str:
    from pypdf import PdfReader
    from pypdf.errors import PyPdfError

    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            raise FileError("PDF parol bilan himoyalangan.")
        total = len(reader.pages)
        chunks = []
        size = 0
        for page in reader.pages[:MAX_PDF_PAGES]:
            t = (page.extract_text() or "").strip()
            if t:
                chunks.append(t)
                size += len(t)
            if size > MAX_CHARS:
                break
    except FileError:
        raise
    except (PyPdfError, ValueError, OSError, KeyError) as e:
        raise FileError("PDF faylni o'qib bo'lmadi.") from e

    text = "\n\n".join(chunks).strip()
    if not text:
        raise FileError(
            "PDF ichida matn topilmadi (skaner qilingan bo'lishi mumkin). "
            "Uni rasm sifatida yuboring."
        )
    if total > MAX_PDF_PAGES:
        text += f"\n...[faqat dastlabki {MAX_PDF_PAGES} bet o'qildi, jami {total} bet]"
    return _truncate(text)


def extract_excel_text(data: bytes) -> str:
    from openpyxl import load_workbook

    try:
        wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    except Exception as e:  # openpyxl turli xatolar ko'taradi
        raise FileError("Excel faylni o'qib bo'lmadi (.xlsx kerak).") from e

    parts = []
    try:
        for ws in wb.worksheets[:MAX_SHEETS]:
            lines = []
            for i, row in enumerate(ws.iter_rows(values_only=True)):
                if i >= MAX_ROWS:
                    lines.append(f"...[faqat dastlabki {MAX_ROWS} qator ko'rsatildi]")
                    break
                cells = ["" if c is None else str(c) for c in row[:MAX_COLS]]
                if any(cells):
                    lines.append(" | ".join(cells))
            if lines:
                parts.append(f"## Varaq: {ws.title}\n" + "\n".join(lines))
        if len(wb.worksheets) > MAX_SHEETS:
            parts.append(f"...[faqat dastlabki {MAX_SHEETS} varaq o'qildi]")
    finally:
        wb.close()

    if not parts:
        raise FileError("Excel fayl bo'sh ko'rinadi.")
    return _truncate("\n\n".join(parts))


def extract_csv_text(data: bytes) -> str:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            text = data.decode("cp1251")
        except UnicodeDecodeError as e:
            raise FileError("CSV kodirovkasini aniqlab bo'lmadi.") from e

    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    lines = []
    for i, row in enumerate(csv.reader(io.StringIO(text), dialect)):
        if i >= MAX_ROWS:
            lines.append(f"...[faqat dastlabki {MAX_ROWS} qator ko'rsatildi]")
            break
        lines.append(" | ".join(row[:MAX_COLS]))
    if not any(lines):
        raise FileError("CSV fayl bo'sh ko'rinadi.")
    return _truncate("\n".join(lines))


def classify(filename: str | None, mime: str | None) -> str | None:
    """'pdf' | 'excel' | 'csv' | 'image' yoki qo'llab-quvvatlanmasa None."""
    name = (filename or "").lower()
    mime = (mime or "").lower()
    if mime in IMAGE_MIMES:
        return "image"
    if name.endswith(".pdf") or mime == "application/pdf":
        return "pdf"
    if name.endswith(EXCEL_EXT):
        return "excel"
    if name.endswith(".csv") or mime == "text/csv":
        return "csv"
    return None


def extract_text(kind: str, data: bytes) -> str:
    if kind == "pdf":
        return extract_pdf_text(data)
    if kind == "excel":
        return extract_excel_text(data)
    if kind == "csv":
        return extract_csv_text(data)
    raise FileError("Bu fayl turi qo'llab-quvvatlanmaydi.")
