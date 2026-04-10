import time, logging
from ..models.product import SyncResult
logger = logging.getLogger(__name__)

class SyncEngine:
    def __init__(self, source, dest, config):
        self.source = source
        self.dest = dest
        self.batch_size = config.get("batch_size", 100)

    def delta_sync(self, since):
        """BUG: Not filtering by updated_at. See issue #1."""
        start = time.time()
        result = SyncResult()
        products = self.source.fetch_products_since(since)
        result.total_processed = len(products)
        for batch in self._chunk(products, self.batch_size):
            br = self.dest.upsert_products(batch)
            result.created += br.get("created", 0)
            result.updated += br.get("updated", 0)
        result.duration_seconds = time.time() - start
        return result

    def _chunk(self, items, size):
        for i in range(0, len(items), size): yield items[i:i+size]
