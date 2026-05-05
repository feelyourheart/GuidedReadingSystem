"""
学习报告API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import logging

from app.database import get_db
from app.schemas.schemas import (
    GenerateReportRequest,
    GenerateReportResponse
)
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["reports"])
logger = logging.getLogger(__name__)

# 报告服务实例
report_service = ReportService()


@router.post("/generate", response_model=GenerateReportResponse)
async def generate_report(
    request: GenerateReportRequest,
    db: Session = Depends(get_db)
):
    """
    生成学习报告

    Args:
        request: 生成报告请求
        db: 数据库会话

    Returns:
        生成报告响应
    """
    try:
        result = await report_service.generate_report(request, db)
        return result
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"生成学习报告失败: {str(e)}")
