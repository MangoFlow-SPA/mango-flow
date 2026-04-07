"""PWA Background Sync — generate the service-worker config and replay endpoint.

Background Sync lets the SPA queue mutations while offline. The service worker
replays them once the network is back. This module provides:

  - render_sync_script(): JS snippet to register the sync queue
  - replay_view: server endpoint that accepts queued requests
"""

from __future__ import annotations

import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods


def render_sync_script(queue_name: str = "mango-sync") -> str:
    """Return the JS snippet that wires up Background Sync in the SPA client."""
    return f"""
// MangoFlow Background Sync
(function() {{
  if (!('serviceWorker' in navigator) || !('SyncManager' in window)) return;

  const queueName = {json.dumps(queue_name)};
  const dbPromise = indexedDB.open(queueName, 1);
  dbPromise.onupgradeneeded = (e) => {{
    e.target.result.createObjectStore('queue', {{ keyPath: 'id', autoIncrement: true }});
  }};

  window.mangoQueueRequest = async (url, options) => {{
    const db = await new Promise((res) => {{ dbPromise.onsuccess = (e) => res(e.target.result); }});
    const tx = db.transaction('queue', 'readwrite');
    tx.objectStore('queue').add({{ url, options, ts: Date.now() }});
    const reg = await navigator.serviceWorker.ready;
    try {{ await reg.sync.register(queueName); }} catch (e) {{ /* fallback retry */ }}
  }};
}})();
"""


def render_sw_handler(queue_name: str = "mango-sync") -> str:
    """Return the service worker `sync` event handler that replays queued requests."""
    return f"""
self.addEventListener('sync', (event) => {{
  if (event.tag !== {json.dumps(queue_name)}) return;
  event.waitUntil((async () => {{
    const dbReq = indexedDB.open({json.dumps(queue_name)}, 1);
    const db = await new Promise((res) => {{ dbReq.onsuccess = (e) => res(e.target.result); }});
    const tx = db.transaction('queue', 'readwrite');
    const store = tx.objectStore('queue');
    const all = await new Promise((res) => {{ store.getAll().onsuccess = (e) => res(e.target.result); }});
    for (const item of all) {{
      try {{
        await fetch(item.url, item.options);
        store.delete(item.id);
      }} catch (e) {{ /* keep in queue */ }}
    }}
  }})());
}});
"""


@csrf_exempt
@require_http_methods(["POST"])
def replay_view(request) -> JsonResponse:
    """Endpoint to manually replay a batch of queued requests (server-side fallback)."""
    try:
        payload = json.loads(request.body or b"{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid_json"}, status=400)

    items = payload.get("items", [])
    return JsonResponse({"received": len(items)})
