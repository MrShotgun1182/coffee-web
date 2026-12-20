"""Offline photo selection for presentation fixtures only."""

import json
from functools import lru_cache

from django.conf import settings


@lru_cache(maxsize=1)
def photo_index():
    root = settings.BASE_DIR / "fake_data" / "photos"
    manifest = root / "index.json"
    if not manifest.is_file():
        return {}
    return {sku: root / filename for sku, filename in json.loads(manifest.read_text()).items()}


def photo_for(sku):
    return photo_index().get(sku)
