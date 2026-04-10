"""Refactored sync engine with protocol-based connectors."""
import time, logging
from typing import List, Dict, Protocol
from datetime import datetime, timezone
from dataclasses import dataclass, field
from ..models.product import Product, SyncResult
logger = logging.getLogger(__name__)

@dataclass
class BatchContext:
    batch_number: int
    total_batches: int
    job_id: str
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

class SourceConnector(Protocol):
    def fetch_all_products(self) -> List[Product]: ...
    def fetch_products_since(self, since: datetime) -> List[Product]: ...

class DestinationConnector(Protocol):
    def upsert_products(self, products: List[Product], ctx: BatchContext) -> Dict[str, int]: ...

class ConflictResolver:
    def __init__(self, strategy="last_write_wins"): self.strategy = strategy
    def resolve(self, src, dst):
        if self.strategy == "last_write_wins":
            return src if (src.updated_at or datetime.min) >= (dst.updated_at or datetime.min) else dst
        return src

class SyncEngine:
    def __init__(self, source, dest, config, resolver=None):
        self.source = source
        self.dest = dest
        self.batch_size = config.get("batch_size", 100)
        self.resolver = resolver or ConflictResolver()

    def full_sync(self, job_id="manual"):
        start = time.time()
        result = SyncResult()
        products = self.source.fetch_all_products()
        result.total_processed = len(products)
        batches = list(self._chunk(products, self.batch_size))
        for i, batch in enumerate(batches):
            ctx = BatchContext(i+1, len(batches), job_id)
            try:
                br = self.dest.upsert_products(batch, ctx)
                result.created += br.get("created", 0)
                result.updated += br.get("updated", 0)
            except Exception as e:
                logger.error(f"Batch {i+1} failed: {e}")
                result.errors += len(batch)
        result.duration_seconds = time.time() - start
        return result

    def _chunk(self, items, size):
        for i in range(0, len(items), size): yield items[i:i+size]
