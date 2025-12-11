"""NVD response schemas."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from pydantic import Field, TypeAdapter, BaseModel


@dataclass(kw_only=True, frozen=True)
class NVDCVEDescriptionSchema:
    """Schema for NVD CVE Description."""

    lang: str
    value: str


@dataclass(kw_only=True, frozen=True)
class NVDReferenceSchema:
    """Schema for NVD Reference."""

    url: str


class NVDCVSSDataSchema(BaseModel):
    """Schema for NVD CVSS Data."""

    base_score: float = Field(alias="baseScore")


class NVDCVSSMetricV2Schema(BaseModel):
    """Schema for NVD CVSS Metric V2."""

    cvss_data: NVDCVSSDataSchema = Field(alias="cvssData")
    base_severity: str = Field(alias="baseSeverity")


class NVDMetricsSchema(BaseModel):
    """Schema for NVD Metrics."""

    cvss_metric_v2: Sequence[NVDCVSSMetricV2Schema] | None = Field(
        default=None, alias="cvssMetricV2"
    )


@dataclass(kw_only=True, frozen=True)
class NVDCVESchema:
    """Schema for NVD CVE."""

    id: str
    descriptions: Sequence[NVDCVEDescriptionSchema]
    published: datetime
    references: Sequence[NVDReferenceSchema]
    metrics: NVDMetricsSchema


@dataclass(kw_only=True, frozen=True)
class NVDVulnerabilitySchema:
    """Schema for NVD Vulnerability."""

    cve: NVDCVESchema


@dataclass(kw_only=True, frozen=True)
class NVDCVEsResponseSchema:
    """Schema for NVD CVEs Response."""

    vulnerabilities: Sequence[NVDVulnerabilitySchema]


nvd_cves_response_model_adapter = TypeAdapter(NVDCVEsResponseSchema)
