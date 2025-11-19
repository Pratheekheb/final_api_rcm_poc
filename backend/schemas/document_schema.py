from pydantic import BaseModel
from typing import Optional

class Document(BaseModel):
    doc_name: str
    type: str
    extracted_text: str
    clinical_data: Optional[str] = None
