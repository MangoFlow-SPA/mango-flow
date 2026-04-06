"""Tests for the MangoFlow store system (Python side)."""

import pytest

from mangoflow.core.stores.decorator import store, persist, StoreMeta
from mangoflow.core.stores.mutations import mutations, MutationDescriptor
from mangoflow.core.stores.computed import computed, ComputedDescriptor
from mangoflow.core.stores.registry import StoreRegistry
from mangoflow.core.stores.serializer import serialize_store_def, serialize_all_stores
from mangoflow.core.stores.helpers import store_update


# ── Mutation Descriptors ──


class TestMutations:
    def test_set(self):
        m = mutations.set("name")
        assert m.op == "set"
        assert m.target_field == "name"

    def test_reset(self):
        m = mutations.reset("items")
        assert m.op == "reset"
        assert m.target_field == "items"

    def test_toggle(self):
        m = mutations.toggle("visible")
        assert m.op == "toggle"

    def test_increment(self):
        m = mutations.increment("count", by=5)
        assert m.op == "increment"
        assert m.kwargs["by"] == 5

    def test_decrement(self):
        m = mutations.decrement("count")
        assert m.op == "decrement"
        assert m.kwargs["by"] == 1

    def test_append(self):
        m = mutations.append("items")
        assert m.op == "append"

    def test_prepend(self):
        m = mutations.prepend("items")
        assert m.op == "prepend"

    def test_filter_out(self):
        m = mutations.filter_out("items", by="product_id")
        assert m.op == "filter_out"
        assert m.kwargs["by"] == "product_id"

    def test_update_where(self):
        m = mutations.update_where("items", match="id", set="quantity")
        assert m.op == "update_where"
        assert m.kwargs["match"] == "id"

    def test_sort(self):
        m = mutations.sort("items", by="name", desc=True)
        assert m.op == "sort"
        assert m.kwargs["desc"] is True

    def test_clear_all(self):
        m = mutations.clear_all()
        assert m.op == "clear_all"

    def test_merge(self):
        m = mutations.merge("settings")
        assert m.op == "merge"


# ── Computed Descriptors ──


class TestComputed:
    def test_sum(self):
        c = computed.sum("items", "price * quantity")
        assert c.op == "sum"
        assert c.source_field == "items"
        assert c.expression == "price * quantity"

    def test_count(self):
        c = computed.count("items")
        assert c.op == "count"

    def test_count_where(self):
        c = computed.count_where("items", "active == True")
        assert c.op == "count_where"
        assert c.expression == "active == True"

    def test_min(self):
        c = computed.min("items", "price")
        assert c.op == "min"

    def test_max(self):
        c = computed.max("items", "price")
        assert c.op == "max"

    def test_any(self):
        c = computed.any("items", "active")
        assert c.op == "any"

    def test_all(self):
        c = computed.all("items", "active")
        assert c.op == "all"

    def test_expr(self):
        c = computed.expr("len(items) == 0")
        assert c.op == "expr"
        assert c.expression == "len(items) == 0"

    def test_format(self):
        c = computed.format("{total} {currency}")
        assert c.op == "format"
        assert c.expression == "{total} {currency}"


# ── Store Decorator ──


class TestStoreDecorator:
    def test_basic_store(self):
        @store
        class TestStore:
            count: int = 0
            name: str = "default"

        assert TestStore._is_store is True
        meta = TestStore._store_meta
        assert meta.name == "test"
        assert meta.state_fields == {"count": 0, "name": "default"}

    def test_store_name_conversion(self):
        @store
        class CartStore:
            items: list = []

        assert CartStore._store_meta.name == "cart"

        @store
        class OnlineUsersStore:
            count: int = 0

        assert OnlineUsersStore._store_meta.name == "online_users"

    def test_store_with_mutations(self):
        @store
        class MyStore:
            items: list = []
            clear = mutations.reset("items")
            remove = mutations.filter_out("items", by="id")

        meta = MyStore._store_meta
        assert len(meta.mutations) == 2
        assert meta.mutations[0].method_name == "clear"
        assert meta.mutations[1].method_name == "remove"

    def test_store_with_computeds(self):
        @store
        class MyStore:
            items: list = []
            total = computed.sum("items", "price")
            count = computed.count("items")

        meta = MyStore._store_meta
        assert len(meta.computeds) == 2
        assert meta.computeds[0].property_name == "total"

    def test_store_with_persist(self):
        @store
        @persist
        class PersistStore:
            items: list = []

        assert PersistStore._store_meta.persist is True

    def test_persist_before_store(self):
        @persist
        @store
        class PersistStore2:
            data: str = ""

        assert PersistStore2._store_meta.persist is True

    def test_store_version_changes_with_schema(self):
        @store
        class V1:
            name: str = ""

        @store
        class V2:
            name: str = ""
            age: int = 0

        assert V1._store_meta.version != V2._store_meta.version


# ── Registry ──


class TestStoreRegistry:
    def test_scan_discovers_stores(self, tmp_path):
        stores_dir = tmp_path / "stores"
        stores_dir.mkdir()
        (stores_dir / "cart.py").write_text(
            "from mangoflow.core.stores.decorator import store\n"
            "from mangoflow.core.stores.mutations import mutations\n\n"
            "@store\n"
            "class CartStore:\n"
            "    items: list = []\n"
            "    clear = mutations.reset('items')\n",
            encoding="utf-8",
        )

        registry = StoreRegistry()
        registry.scan(stores_dir)

        assert registry.get("cart") is not None
        meta = registry.get_meta("cart")
        assert "items" in meta.state_fields

    def test_scan_empty_dir(self, tmp_path):
        stores_dir = tmp_path / "stores"
        stores_dir.mkdir()

        registry = StoreRegistry()
        registry.scan(stores_dir)

        assert registry.all() == {}

    def test_manual_register(self):
        @store
        class TestStore:
            value: int = 0

        registry = StoreRegistry()
        registry.register(TestStore)

        assert registry.get("test") is not None


# ── Serializer ──


class TestSerializer:
    def test_serialize_store_def(self):
        @store
        class CartStore:
            items: list = []
            currency: str = "XOF"
            total = computed.sum("items", "price * quantity")
            clear = mutations.reset("items")

        serialized = serialize_store_def(CartStore._store_meta)

        assert serialized["name"] == "cart"
        assert serialized["state"]["items"] == []
        assert serialized["state"]["currency"] == "XOF"
        assert len(serialized["mutations"]) == 1
        assert serialized["mutations"][0]["op"] == "reset"
        assert len(serialized["computeds"]) == 1
        assert serialized["computeds"][0]["op"] == "sum"
        assert serialized["persist"] is False
        assert isinstance(serialized["version"], int)

    def test_serialize_all_stores(self):
        @store
        class A:
            x: int = 0

        @store
        class B:
            y: str = ""

        all_metas = {"a": A._store_meta, "b": B._store_meta}
        result = serialize_all_stores(all_metas)

        assert "a" in result
        assert "b" in result


# ── Helpers ──


class TestStoreUpdate:
    def test_state_update(self):
        result = store_update("cart", items=[1, 2, 3])
        assert result == {"store_updates": {"cart": {"items": [1, 2, 3]}}}

    def test_mutation_update(self):
        result = store_update("cart", mutations.append("items"))
        assert result["store_updates"]["cart"]["_mutation"]["op"] == "append"

    def test_dict_update(self):
        result = store_update("cart", {"count": 5})
        assert result["store_updates"]["cart"]["count"] == 5
