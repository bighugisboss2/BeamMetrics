from typing import List

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, JSONResponse

from ..models import UploadResponse, Agent1ProcessRequest, Agent1ProcessResponse
from ..services import storage
from ..services.doc_processing import load_text_from_path, split_text
from ..services.summarizer import run_summarization
from ..services.exporters import export_summary_to_docx

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload(files: List[UploadFile] = File(...), summary_type: str = Form("full")):
	file_ids: List[str] = []
	for f in files:
		file_id, _ = storage.save_upload_file(f, f.filename)
		file_ids.append(file_id)
	upload_id = storage.generate_id("upload")
	return UploadResponse(upload_id=upload_id, file_ids=file_ids)


MAX_RAW_CHARS = 200_000
PER_FILE_LIMIT = 120_000


MAX_RAW_CHARS = 60_000  # total chars across all files to consider
PER_FILE_LIMIT = 40_000  # per-file cap before chunking
MAX_CHUNKS = 8  # safety cap on number of chunks forwarded to LLM


@router.post("/process")
async def process(req: Agent1ProcessRequest):
	try:
        # Build chunks incrementally to avoid a giant concatenated string
        chunks: List[str] = []
        total_chars = 0
        for fid in req.file_ids:
            path = storage.get_file_path(fid)
            text = load_text_from_path(path) or ""
            if not text:
                continue
            if len(text) > PER_FILE_LIMIT:
                text = text[:PER_FILE_LIMIT]
            for ch in split_text(text):
                if len(ch) == 0:
                    continue
                if total_chars + len(ch) > MAX_RAW_CHARS:
                    break
                chunks.append(ch)
                total_chars += len(ch)
                if len(chunks) >= MAX_CHUNKS:
                    break
            if total_chars >= MAX_RAW_CHARS or len(chunks) >= MAX_CHUNKS:
                break

        result = run_summarization(chunks, req.summary_type, req.prompt)
		summary_record = {
			"summary_type": req.summary_type,
            "summary_text": result.get("summary_text", ""),
            "entities": result.get("entities", [])[:200],
            "visualization": result.get("visualization", {}),
		}
		summary_id = storage.register_summary(summary_record)


        payload = {
            "summary_id": summary_id,
            "summary_text": summary_record["summary_text"],
            "entities": summary_record["entities"],
            "visualization": summary_record["visualization"],
        }
		return JSONResponse(content=payload)
	except FileNotFoundError as e:
		return JSONResponse(status_code=400, content={"detail": str(e)})
	except Exception as e:
		return JSONResponse(status_code=500, content={"detail": f"processing_error: {type(e).__name__}: {e}"})


@router.get("/export")
async def export(summary_id: str):
	try:
		data = storage.get_summary(summary_id)
		out_path = storage.write_export_file(f"{summary_id}.docx")
		export_summary_to_docx(out_path, data["summary_text"], data["entities"]) 
		return FileResponse(path=str(out_path), filename=f"{summary_id}.docx", media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
	except KeyError:
		raise HTTPException(status_code=404, detail="Unknown summary_id")
	except Exception as e:
		raise HTTPException(status_code=500, detail=str(e)) 