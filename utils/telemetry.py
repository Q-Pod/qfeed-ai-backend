from opentelemetry import trace
from opentelemetry.trace import NonRecordingSpan


def attach_session_attributes(
    session_id: str | None = None,
    user_id: str | None = None,
    interview_type: str | None = None,
    question_number: int | None = None,
) -> None:
    """
    현재 활성 OTel span에 qfeed 세션 메타데이터를 추가한다.
    auto-instrumentation이 만든 span을 재사용하므로 새 span을 생성하지 않는다.
    span이 없는 경우(NonRecordingSpan) 조용히 무시한다.
    """
    span = trace.get_current_span()

    # span이 실제로 recording 중인 경우에만 attribute를 추가
    # (샘플링에서 제외된 span은 NonRecordingSpan으로, attribute 추가가 no-op임)
    if isinstance(span, NonRecordingSpan):
        return

    if session_id is not None:
        span.set_attribute("qfeed.session_id", str(session_id))
    if user_id is not None:
        span.set_attribute("qfeed.user_id", str(user_id))
    if interview_type is not None:
        span.set_attribute("qfeed.interview_type", str(interview_type))
    if question_number is not None:
        span.set_attribute("qfeed.question_number", int(question_number))