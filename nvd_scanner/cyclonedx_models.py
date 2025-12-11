from typing import Sequence

from pydantic import BaseModel


class Component(BaseModel):
    """"""

    purl: str | None = None


class CycloneDxModel(BaseModel):
    """"""

    components: Sequence[Component]
