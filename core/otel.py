import os
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.sdk.trace.sampling import (
    ParentBased, TraceIdRatioBased, ALWAYS_ON
)

from core.config import get_settings

def setup_otel(app) -> None:
    """OTel TracerProvider 초기화 및 FastAPI 자동 계측 등록"""

    settings = get_settings()

    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    service_name = os.getenv("OTEL_SERVICE_NAME", "qfeed-ai")
    environment = settings.ENVIRONMENT

    sampler_arg = float(os.getenv("OTEL_TRACES_SAMPLER_ARG", "1.0"))
    sampler_type = os.getenv("OTEL_TRACES_SAMPLER", "parentbased_traceidratio")

    if sampler_type == "parentbased_traceidratio":
        sampler = ParentBased(root=TraceIdRatioBased(sampler_arg))
    elif sampler_type == "always_on":
        sampler = ALWAYS_ON
    else:
        sampler = ParentBased(root=TraceIdRatioBased(sampler_arg))

    resource = Resource.create({
        SERVICE_NAME: service_name,
        "deployment.environment": environment,
        "cluster": "k8s-cluster",
    })

    exporter = OTLPSpanExporter(endpoint=endpoint)

    provider = TracerProvider(resource=resource, sampler=sampler)
    provider.add_span_processor(BatchSpanProcessor(exporter))
    trace.set_tracer_provider(provider)

    # FastAPI HTTP 요청/응답 자동 계측
    FastAPIInstrumentor.instrument_app(
        app,
        excluded_urls="/ai,/metrics"
    )

    # httpx 외부 API 호출 자동 계측 (LLM API 등)
    HTTPXClientInstrumentor().instrument()