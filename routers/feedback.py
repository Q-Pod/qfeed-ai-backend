# routers/feedback.py
from fastapi import APIRouter

from schemas.feedback import FeedbackRequest, FeedbackResponse
from services.feedback_service import FeedbackService
from core.logging import get_logger, log_execution_time, update_user_id
from utils.telemetry import attach_session_attributes
from opentelemetry import trace

router = APIRouter()
logger = get_logger(__name__)

@router.post("/interview/feedback/request", response_model=FeedbackResponse)
@log_execution_time(logger)
async def request_feedback(request: FeedbackRequest,):
    """
    면접 답변에 대한 피드백 생성
    """
    update_user_id(str(request.user_id))

    attach_session_attributes(
        session_id=str(request.session_id) if request.session_id else None,
        user_id=str(request.user_id),
        interview_type=request.interview_type.value,
    )
    
    logger.info(
        f"feedback generate request | questionId={request.question_id}, "
        f"sessionId={request.session_id}, type={request.interview_type.value}"
    )
    service = FeedbackService()
    response = await service.generate_feedback(request)
    
    trace.get_current_span().set_attribute("qfeed.feedback.generated", True)
    logger.info("feedback generate success")
    
    return response

