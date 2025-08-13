import os
import shutil
import uuid
from pathlib import Path
from typing import Dict, Any, Tuple

BASE_DIR = Path(__file__).resolve().parents[2]
STORAGE_DIR = BASE_DIR / "storage"
UPLOADS_DIR = STORAGE_DIR / "uploads"
EXPORTS_DIR = STORAGE_DIR / "exports"
DATA_DIR = STORAGE_DIR / "data"

for d in (UPLOADS_DIR, EXPORTS_DIR, DATA_DIR):
    d.mkdir(parents=True, exist_ok=True)


class InMemoryRegistry:
    summaries: Dict[str, Dict[str, Any]] = {}
    organizations: Dict[str, Dict[str, Any]] = {}
    files: Dict[str, Dict[str, Any]] = {}


def generate_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def save_upload_file(file_obj, filename: str) -> Tuple[str, Path]:
    file_id = generate_id("file")
    dest_dir = UPLOADS_DIR / file_id
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / filename

    with open(dest_path, "wb") as f:
        shutil.copyfileobj(file_obj.file, f)

    InMemoryRegistry.files[file_id] = {
        "file_id": file_id,
        "filename": filename,
        "path": str(dest_path),
        "size": dest_path.stat().st_size,
    }
    return file_id, dest_path


def get_file_path(file_id: str) -> Path:
    meta = InMemoryRegistry.files.get(file_id)
    if not meta:
        raise FileNotFoundError(f"Unknown file_id: {file_id}")
    return Path(meta["path"]) 


def register_summary(summary: Dict[str, Any]) -> str:
    summary_id = generate_id("summary")
    InMemoryRegistry.summaries[summary_id] = summary
    return summary_id


def get_summary(summary_id: str) -> Dict[str, Any]:
    data = InMemoryRegistry.summaries.get(summary_id)
    if not data:
        raise KeyError(f"Unknown summary_id: {summary_id}")
    return data


def register_organization(org: Dict[str, Any]) -> str:
    org_id = generate_id("org")
    InMemoryRegistry.organizations[org_id] = org
    return org_id


def get_organization(org_id: str) -> Dict[str, Any]:
    data = InMemoryRegistry.organizations.get(org_id)
    if not data:
        raise KeyError(f"Unknown organization_id: {org_id}")
    return data


def write_export_file(filename: str) -> Path:
    path = EXPORTS_DIR / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    return path 