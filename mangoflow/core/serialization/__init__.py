"""MangoFlow model serialization system.

Automatically serialize Django models to JSON with configurable field control.

Usage in models:
    class Post(models.Model):
        title = models.CharField(max_length=200)
        content = models.TextField()
        password_hash = models.CharField(max_length=128)

        class Serialization:
            fields = ['id', 'title', 'created_at']
            relations = {'author': ['id', 'name']}
            computed = ['reading_time']
"""

from mangoflow.core.serialization.engine import serialize_instance, serialize_queryset

__all__ = ["serialize_instance", "serialize_queryset"]
