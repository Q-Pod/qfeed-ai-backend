from opentelemetry import trace
from opentelemetry.trace import NonRecordingSpan


def attach_session_attributes(
    session_id: str | None = None,
    user_id: str | None = None,
    interview_type: str | None = None,
) -> None:
    """
    현재 활성 OTel span에 qfeed 세션 메타데이터를 추가한다.
    auto-instrumentation이 만든 span을 재사용하므로 새 span을 생성하지 않는다.
    span이 없는 경우(NonRecordingSpan) 조용히 무시한다.
    """

    # span이 실제로 recording 중인 경우에만 attribute를 추가
    # (샘플링에서 제외된 span은 NonRecordingSpan으로, attribute 추가가 no-op임)
    # if isinstance(span, NonRecordingSpan):
    #    return
    # 속성 추가 비용이 크지 않으므로, NonRecordingSpan인 경우에도 그냥 set_attribute를 호출
    
    span = trace.get_current_span()
    span.set_attribute("qfeed.session_id", session_id)
    span.set_attribute("qfeed.user_id", user_id)
    span.set_attribute("qfeed.interview_type", interview_type)