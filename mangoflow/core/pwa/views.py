"""PWA views — manifest.json and service worker."""

from __future__ import annotations

import json

from django.conf import settings
from django.http import HttpResponse, JsonResponse


def manifest_json(request) -> JsonResponse:
    """Serve the PWA manifest.json auto-generated from config."""
    config = getattr(settings, "MANGOFLOW_CONFIG", None)
    pwa = getattr(config, "pwa", None) if config else None

    manifest = {
        "name": getattr(pwa, "name", "") or getattr(config, "name", "MangoFlow App"),
        "short_name": getattr(pwa, "short_name", "") or getattr(config, "name", "App"),
        "start_url": "/",
        "display": "standalone",
        "background_color": "#ffffff",
        "theme_color": getattr(pwa, "theme_color", "#e94560") if pwa else "#e94560",
    }

    return JsonResponse(manifest)


def service_worker(request) -> HttpResponse:
    """Serve a basic service worker."""
    sw_js = """
// MangoFlow Service Worker
const CACHE_NAME = 'mango-v1';
const OFFLINE_URL = '/offline';

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      return cache.addAll([OFFLINE_URL]);
    })
  );
  self.skipWaiting();
});

self.addEventListener('fetch', (event) => {
  if (event.request.mode === 'navigate') {
    event.respondWith(
      fetch(event.request).catch(() => caches.match(OFFLINE_URL))
    );
  }
});
"""
    return HttpResponse(sw_js.strip(), content_type="application/javascript")
