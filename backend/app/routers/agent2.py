from typing import List, Dict, Any

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from ..models import UploadResponse, Agent2OrganizeRequest, Agent2OrganizeResponse
from ..services import storage
from ..services.organizer import organize_files
from ..services.exporters import export_structure_to_zip

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_project(files: List[UploadFile] = File(...)):
    file_ids: List[str] = []
    for f in files:
        file_id, _ = storage.save_upload_file(f, f.filename)
        file_ids.append(file_id)
    upload_id = storage.generate_id("upload")
    return UploadResponse(upload_id=upload_id, file_ids=file_ids)


@router.post("/organize", response_model=Agent2OrganizeResponse)
async def organize(req: Agent2OrganizeRequest):
    try:
        file_id_to_path = {fid: storage.get_file_path(fid) for fid in req.file_ids}
        result = organize_files(file_id_to_path, req.structure_model)
        org_record = {
            "structure": result["structure_tree"],
            "mapping": result["mapping"],
        }
        organization_id = storage.register_organization(org_record)

        return Agent2OrganizeResponse(
            organization_id=organization_id,
            structure=result["structure_tree"],
            mapping=result["mapping"],
            visualization={"tree": result["structure_tree"]},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export")
async def export(organization_id: str):
    try:
        data = storage.get_organization(organization_id)
        out_path = storage.write_export_file(f"{organization_id}.zip")
        # Build a synthetic base folder path aligned with how files are stored
        base_folder = storage.UPLOADS_DIR
        export_structure_to_zip(out_path, base_folder, data["mapping"]) 
        return FileResponse(path=str(out_path), filename=f"{organization_id}.zip", media_type="application/zip")
    except KeyError:
        raise HTTPException(status_code=404, detail="Unknown organization_id")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 