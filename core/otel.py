import os
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor

from core.config import get_settings

def setup_otel(app) -> None:
    """OTel TracerProvider 초기화 및 FastAPI 자동 계측 등록"""

    settings = get_settings()

    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    service_name = os.getenv("OTEL_SERVICE_NAME", "qfeed-ai")
    environment = settings.ENVIRONMENT

    resource = Resource.create({
        SERVICE_NAME: service_name,
        "deployment.environment": environment,
        "cluster": "k8s-cluster",
    })

    exporter = OTLPSpanExporter(endpoint=endpoint)

    provider = TracerProvider(resource=resource)
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)

    # FastAPI HTTP 요청/응답 자동 계측
    FastAPIInstrumentor.instrument_app(app)

    # httpx 외부 API 호출 자동 계측 (LLM API 등)
    HTTPXClientInstrumentor().instrument()