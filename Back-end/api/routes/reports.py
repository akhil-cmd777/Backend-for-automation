from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional
from services.auth_service import AuthService
from services.report_service import ReportService

router = APIRouter()
security = HTTPBearer()

class SendReportRequest(BaseModel):
    report_id: Optional[str] = None
    target: Optional[str] = None
    report_type: str = "vulnerability"
    notify: bool = False

class ReportResponse(BaseModel):
    id: str
    target: Optional[str] = None
    report_type: Optional[str] = None
    status: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    pdf_url: Optional[str] = None


def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)):
    auth = AuthService()
    try:
        return auth.get_current_admin(credentials.credentials)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.get("/reports", response_model=List[ReportResponse])
def list_reports(admin: str = Depends(get_current_admin)):
    report_service = ReportService()
    return report_service.list_reports()

@router.get("/reports/{report_id}", response_model=ReportResponse)
def get_report(report_id: str, admin: str = Depends(get_current_admin)):
    report_service = ReportService()
    item = report_service.get_report(report_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")
    return item

@router.post("/send-report")
def send_report(request: SendReportRequest, admin: str = Depends(get_current_admin)):
    report_service = ReportService()
    if request.report_id:
        if request.notify:
            report_service.trigger_notification(request.report_id)
            return {"report_id": request.report_id, "status": "notification_queued"}

        report_service.trigger_report(request.report_id)
        return {"report_id": request.report_id, "status": "queued"}

    if not request.target:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="target is required when report_id is not provided"
        )

    report_id = report_service.create_report_request(request.target, request.report_type)
    return {"report_id": report_id, "status": "queued"}
