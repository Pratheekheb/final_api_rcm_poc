import os
import json
from fastapi import APIRouter
from schemas.document_schema import Document
BASE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "requests")



router=APIRouter()
# ---------------------------------------------------------
# 1. GET /request  → list all request summaries
# ---------------------------------------------------------
@router.get("/request/stats")
async def get_stats():

    return {
        "active_authorizations": 4,
        "approval_rate": "75%",
        "avg_turnaround": "8.5 mins",
        "revenue_at_stake": "$847K",
        "first_pass_resolution": "98.2%",
        "avg_days_in_ar": "3.2 days",
        "staff_capacity_freed": "76%"
    }
@router.get("/request")
async def list_requests():

    if not os.path.exists(BASE_DIR):
        return {"status": "Success", "requests": []}

    response_list = []

    for member_id in os.listdir(BASE_DIR):
        folder = os.path.join(BASE_DIR, member_id)
        if not os.path.isdir(folder):
            continue

        # load request.json
        request_path = os.path.join(folder, "Patient_Admission.json")
        if not os.path.exists(request_path):
            continue

        with open(request_path, "r") as f:
            req_json = json.load(f)

        # count documents
        docs_path = os.path.join(folder, "documents")
        doc_count = len(os.listdir(docs_path)) if os.path.exists(docs_path) else 0
        procedure_name=req_json["service_details"].get("procedure_name","NA")
        # build summary
        metrics={
            "confidence":94,
            "processing_time":"5m 50s"
        }
        response_list.append({
            "member_id": member_id,
            "procedure_name":procedure_name,
            "metrics":metrics,
            "patient_name": f"{req_json['patient']['firstName']} {req_json['patient']['lastName']}",
            "type_of_service": req_json["admission_details"]["type_of_service"],
            "documents_count": doc_count
        })

    return {"status": "Success", "requests": response_list}



# ---------------------------------------------------------
# 2. GET /request/{member_id} → return full request.json
# ---------------------------------------------------------
@router.get("/request/{member_id}")
async def get_request(member_id: str):

    folder = os.path.join(BASE_DIR, member_id)
    file_path = os.path.join(folder, "Patient_Admission.json")

    if not os.path.exists(file_path):
        return {"status": "Failed", "message": "Request not found"}

    with open(file_path, "r") as f:
        data = json.load(f)

    return {"status": "Success", "data": data}



# ---------------------------------------------------------
# 3. GET /request/document/{member_id}
#    Read text files and convert to response format
# ---------------------------------------------------------
@router.get("/request/document/{member_id}")
async def get_documents(member_id: str):

    folder = os.path.join(BASE_DIR, member_id, "documents")

    if not os.path.exists(folder):
        return {"status": "Failed", "message": "Documents not found"}

    documents = []

    for filename in os.listdir(folder):
        file_path = os.path.join(folder, filename)

        # read document text
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

        # detect type
        doc_type = "Notes"
        if "LAB" in filename.upper() or "STREP" in filename.upper():
            doc_type = "Lab report"
        if "IMAGING" in filename.upper():
            doc_type = "Imaging"
        if "PRESCRIPTION" in filename.upper():
            doc_type = "Prescription"

        documents.append(Document(
            doc_name=filename,
            type=doc_type,
            extracted_text=text,
            clinical_data=None
        ).dict())

    return {"status": "Success", "documents": documents}



# ---------------------------------------------------------
# 4. GET /request/stats → static hardcoded metrics
# ---------------------------------------------------------
