from pathlib import Path
from typing import List, Dict, Any
from zipfile import ZipFile, ZIP_DEFLATED
from docx import Document


def export_summary_to_docx(path: Path, summary_text: str, entities: List[Dict[str, Any]]) -> Path:
    doc = Document()
    doc.add_heading("Summary", level=1)
    for para in summary_text.split("\n\n"):
        doc.add_paragraph(para)

    if entities:
        doc.add_heading("Extracted Entities", level=2)
        for ent in entities:
            doc.add_paragraph(f"- {ent.get('type', 'entity').title()}: {ent.get('name', '')}")

    doc.save(str(path))
    return path


def export_structure_to_zip(path: Path, base_folder: Path, mapping: List[Dict[str, Any]]) -> Path:
    with ZipFile(str(path), "w", ZIP_DEFLATED) as zf:
        for item in mapping:
            src_path = base_folder / item["file_id"] / item["original_name"]
            arcname = Path(item["path_in_structure"]).as_posix()
            if src_path.exists():
                zf.write(str(src_path), arcname)
    return path 