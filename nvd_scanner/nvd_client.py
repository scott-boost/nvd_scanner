from dataclasses import dataclass
from typing import Sequence

from aiohttp import ClientSession

from nvd_scanner.nvd_schemas import (
    NVDVulnerabilitySchema,
    nvd_cves_response_model_adapter,
    NVDCVEsResponseSchema,
)


@dataclass(kw_only=True, frozen=True)
class NVDClient:
    """"""

    session: ClientSession

    async def get_cves(self, cpe: str) -> Sequence[NVDVulnerabilitySchema]:
        url = f"/rest/json/cves/2.0?virtualMatchString={cpe}"
        async with await self.session.get(url) as response:
            response.raise_for_status()
            parsed: NVDCVEsResponseSchema = (
                nvd_cves_response_model_adapter.validate_json(await response.text())
            )
        return parsed.vulnerabilities
