import asyncio
from pathlib import Path

import aiohttp
import tabulate2
from packageurl import PackageURL
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from tqdm import tqdm

from nvd_scanner.cyclonedx_models import CycloneDxModel
from nvd_scanner.db_primer import DBPrimer
from nvd_scanner.db_querying import Purl2CPEQuery
from nvd_scanner.nvd_client import NVDClient


async def main():
    cache_folder = Path(__file__).parent / ".cache"
    async with aiohttp.ClientSession(base_url="https://github.com") as session:
        await DBPrimer(session=session, cache_folder=cache_folder).prime()
    cyclonedx_sbom = (
        input(f"Enter path to sbom (or press enter to use testing default):\n")
        or Path(__file__).parent.parent / "sample_sbom.json"
    )
    sbom = CycloneDxModel.model_validate_json(Path(cyclonedx_sbom).read_bytes())
    engine = create_async_engine(
        f"sqlite+aiosqlite:///{(cache_folder / 'purl2cpe.db').absolute()}"
    )
    conn: AsyncSession
    rows = []
    async with aiohttp.ClientSession(
        base_url="https://services.nvd.nist.gov"
    ) as session:
        nvd_client = NVDClient(session=session)
        async with engine.begin() as conn:
            for index, c in tqdm(enumerate(sbom.components), desc="Scanning packages"):
                if c.purl is None:
                    continue
                parsed_purl = PackageURL.from_string(c.purl)
                query = Purl2CPEQuery.for_purl(parsed_purl)
                cpe = await query.get_cpe(conn)
                if cpe is None:
                    continue
                cves = await nvd_client.get_cves(cpe)
                if not cves:
                    continue
                rows.extend(
                    [
                        [
                            c.purl,
                            cve.cve.id,
                            cve.cve.metrics.cvss_metric_v2[0].base_severity,
                        ]
                        for cve in cves
                    ]
                )
                if index != len(sbom.components) - 1:
                    await asyncio.sleep(6)
    print("Vulnerability Report:")
    print(
        tabulate2.tabulate(
            rows, headers=["Package URL", "CVE", "Severity"], tablefmt="fancy_grid"
        )
    )


if __name__ == "__main__":
    asyncio.run(main())
