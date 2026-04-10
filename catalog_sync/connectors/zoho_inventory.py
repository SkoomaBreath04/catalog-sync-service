import httpx
from ..models.product import Product

class ZohoInventoryConnector:
    BASE_URL = "https://www.zohoapis.com/inventory/v1"
    def __init__(self, org_id, token):
        self.headers = {"Authorization": f"Zoho-oauthtoken {token}"}
        self.params = {"organization_id": org_id}

    def fetch_products_since(self, since):
        """NOTE: Fetches ALL and filters client-side. Root cause of issue #1."""
        all_p = self.fetch_all_products()
        return [p for p in all_p if p.updated_at and p.updated_at >= since]

    def fetch_all_products(self):
        items, page = [], 1
        while True:
            resp = httpx.get(f"{self.BASE_URL}/items", headers=self.headers,
                           params={**self.params, "page": page, "per_page": 200})
            data = resp.json()
            items.extend([Product(sku=i.get("sku",""), name=i.get("name",""),
                price=float(i.get("rate",0)), source="zoho") for i in data.get("items",[])])
            if not data.get("page_context",{}).get("has_more_page"): break
            page += 1
        return items
