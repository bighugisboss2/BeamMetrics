from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    upload_id: str
    file_ids: List[str]
    message: str = "Uploaded successfully"


class Agent1ProcessRequest(BaseModel):
    file_ids: List[str]
    summary_type: str = Field(pattern=r"^(materials|materials_with_suppliers|methods|full)$")
    prompt: Optional[str] = None


class SummaryEntity(BaseModel):
    name: str
    type: str
    attributes: Dict[str, Any] = Field(default_factory=dict)


class SummaryVisualization(BaseModel):
    graph: Dict[str, Any] = Field(default_factory=dict)
    tables: Dict[str, Any] = Field(default_factory=dict)


class Agent1ProcessResponse(BaseModel):
    summary_id: str
    summary_text: str
    entities: List[SummaryEntity] = Field(default_factory=list)
    visualization: SummaryVisualization


class Agent1ExportResponse(BaseModel):
    detail: str = "DOCX is being returned as a file response"


class Agent2OrganizeRequest(BaseModel):
    file_ids: List[str]
    structure_model: Dict[str, Any]


class OrganizedItem(BaseModel):
    file_id: str
    original_name: str
    category: str
    path_in_structure: str


class Agent2OrganizeResponse(BaseModel):
    organization_id: str
    structure: Dict[str, Any]
    mapping: List[OrganizedItem] = Field(default_factory=list)
    visualization: Dict[str, Any] = Field(default_factory=dict)


class Agent2ExportResponse(BaseModel):
    detail: str = "ZIP is being returned as a file response" 