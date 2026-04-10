"""DRAFT — interface will change after sync engine refactor."""
import asyncio, logging
from ..models.product import SyncResult
logger = logging.getLogger(__name__)

class BatchProcessor:
    def __init__(self, batch_size=500, max_concurrent=5):
        self.batch_size = batch_size
        self.max_concurrent = max_concurrent

    async def process_batches(self, items, processor):
        result = SyncResult(total_processed=len(items))
        sem = asyncio.Semaphore(self.max_concurrent)
        async def run(batch):
            async with sem:
                try: return await processor(batch)
                except Exception as e:
                    logger.error(f"Batch error: {e}")
                    return {"created": 0, "updated": 0, "errors": len(batch)}
        for br in await asyncio.gather(*[run(b) for b in self._chunk(items, self.batch_size)]):
            result.created += br.get("created", 0)
            result.errors += br.get("errors", 0)
        return result

    def _chunk(self, items, size):
        for i in range(0, len(items), size): yield items[i:i+size]
