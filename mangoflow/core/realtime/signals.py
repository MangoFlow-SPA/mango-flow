"""Signal handlers that broadcast model changes to live query subscribers."""

from __future__ import annotations

from django.db.models.signals import post_save, post_delete


_signals_connected = False


def setup_realtime_signals() -> None:
    """Connect post_save/post_delete signals for live query broadcasting."""
    global _signals_connected
    if _signals_connected:
        return
    _signals_connected = True

    post_save.connect(_on_model_save)
    post_delete.connect(_on_model_delete)


def _on_model_save(sender, instance, created, **kwargs):
    """Broadcast a save event to live query subscribers."""
    from mangoflow.core.realtime.registry import broadcast_change, get_subscriptions_for_model

    model_label = f"{sender._meta.app_label}.{sender._meta.object_name}"

    # Skip if no subscribers
    if not get_subscriptions_for_model(model_label):
        return

    # Build a minimal serialization
    data = _serialize_for_broadcast(instance)
    broadcast_change(model_label, data, action="create" if created else "update")


def _on_model_delete(sender, instance, **kwargs):
    """Broadcast a delete event."""
    from mangoflow.core.realtime.registry import broadcast_change, get_subscriptions_for_model

    model_label = f"{sender._meta.app_label}.{sender._meta.object_name}"

    if not get_subscriptions_for_model(model_label):
        return

    data = {"id": getattr(instance, "pk", None)}
    broadcast_change(model_label, data, action="delete")


def _serialize_for_broadcast(instance) -> dict:
    """Quick serialization for broadcast — uses MangoFlow serializer."""
    try:
        from mangoflow.core.serialization import serialize_instance
        return serialize_instance(instance)
    except Exception:
        return {"id": getattr(instance, "pk", None)}
