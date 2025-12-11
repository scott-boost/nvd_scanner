from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from tqdm import tqdm

from aiohttp import ClientSession


@dataclass(kw_only=True, frozen=True)
class DBPrimer:
    """"""

    session: ClientSession
    cache_folder: Path

    async def prime(self) -> None:
        if not self.cache_folder.exists():
            self.cache_folder.mkdir(parents=True)
        if (self.cache_folder / "purl2cpe.db").exists():
            print("cache is primed")
            return
        bar = tqdm(desc="Priming cache", total=3)
        async with self.session.get(
            "/scanoss/purl2cpe/raw/refs/heads/main/purl2cpe.db.zip"
        ) as response:
            bar.update(n=1)
            response.raise_for_status()
            with TemporaryDirectory() as tmpdir:
                download_file = Path(tmpdir) / "purl2cpe.db.zip"
                download_file.write_bytes(await response.read())
                bar.update(n=1)
                with ZipFile(download_file, "r") as zip_ref:
                    zip_ref.extractall(self.cache_folder)
                    bar.update(n=1)
        if not (self.cache_folder / "purl2cpe.db").exists():
            raise RuntimeError("Failed to download purl2cpe.db")
