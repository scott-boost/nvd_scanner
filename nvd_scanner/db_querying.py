from dataclasses import dataclass
from typing import Self, Sequence

from cpe import CPE
from packageurl import PackageURL
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db_models import Purl2CPEEntity


@dataclass(kw_only=True, frozen=True)
class Purl2CPEQuery:
    purl: PackageURL

    @classmethod
    def for_purl(cls, purl: PackageURL) -> Self:
        return cls(purl=purl)

    @property
    def simple_purl(self) -> str:
        """"""
        return str(
            PackageURL(
                type=self.purl.type, name=self.purl.name, namespace=self.purl.namespace
            )
        )

    async def get_cpe(self, database_session: AsyncSession) -> str | None:
        """"""
        cpes = (
            (
                await database_session.execute(
                    select(Purl2CPEEntity.cpe).where(
                        Purl2CPEEntity.purl == self.simple_purl
                    )
                )
            )
            .scalars()
            .all()
        )

        for cpe in cpes:
            parsed = CPE(cpe)
            versions = parsed.get_version()
            if versions and versions[0] == self.purl.version:
                return cpe
        return None
