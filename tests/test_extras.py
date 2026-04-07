"""Tests for image processing, ReactiveTestCase, and generate page CLI."""

import pytest


# ── Image processing ──


class TestImageProcessing:
    def test_has_pillow(self):
        from mangoflow.core.uploads.images import has_pillow
        # Always returns a bool
        assert isinstance(has_pillow(), bool)

    def test_get_image_info_invalid(self):
        from mangoflow.core.uploads.images import get_image_info, has_pillow

        if not has_pillow():
            pytest.skip("Pillow not installed")
        assert get_image_info(b"not an image") is None

    def test_resize_image_no_pillow_returns_original(self, monkeypatch):
        from mangoflow.core.uploads import images

        monkeypatch.setattr(images, "has_pillow", lambda: False)
        original = b"raw-bytes"
        assert images.resize_image(original, 100, 100) == original

    def test_resize_image_with_pillow(self):
        from mangoflow.core.uploads.images import resize_image, has_pillow, get_image_info

        if not has_pillow():
            pytest.skip("Pillow not installed")
        from PIL import Image
        import io

        buf = io.BytesIO()
        Image.new("RGB", (800, 600), "red").save(buf, format="PNG")
        original = buf.getvalue()

        resized = resize_image(original, 200, 200, format="webp")
        assert len(resized) > 0
        info = get_image_info(resized)
        assert info is not None
        assert info.width <= 200
        assert info.height <= 200
        assert info.format == "webp"

    def test_convert_to_webp(self):
        from mangoflow.core.uploads.images import convert_to_webp, has_pillow, get_image_info

        if not has_pillow():
            pytest.skip("Pillow not installed")
        from PIL import Image
        import io

        buf = io.BytesIO()
        Image.new("RGB", (50, 50), "blue").save(buf, format="PNG")
        webp = convert_to_webp(buf.getvalue())
        info = get_image_info(webp)
        assert info.format == "webp"


# ── ReactiveTestCase / render_template ──


class TestReactiveTestCase:
    def test_render_template(self):
        from mangoflow.testing import render_template

        html = render_template("<p>{{ name }}</p>", {"name": "MangoFlow"})
        assert html == "<p>MangoFlow</p>"

    def test_assert_has_directive(self):
        from mangoflow.testing import ReactiveTestCase

        tc = ReactiveTestCase()
        html = '<button x-action="cart.add">Buy</button>'
        tc.assertHasDirective(html, "x-action")
        with pytest.raises(AssertionError):
            tc.assertHasDirective(html, "x-missing")

    def test_assert_has_action(self):
        from mangoflow.testing import ReactiveTestCase

        tc = ReactiveTestCase()
        html = '<button x-action="cart.add">Buy</button>'
        tc.assertHasAction(html, "cart.add")
        with pytest.raises(AssertionError):
            tc.assertHasAction(html, "cart.remove")

    def test_assert_tag_count(self):
        from mangoflow.testing import ReactiveTestCase

        tc = ReactiveTestCase()
        html = "<ul><li>a</li><li>b</li><li>c</li></ul>"
        tc.assertTagCount(html, "li", 3)
        with pytest.raises(AssertionError):
            tc.assertTagCount(html, "li", 2)

    def test_assert_has_attr(self):
        from mangoflow.testing import ReactiveTestCase

        tc = ReactiveTestCase()
        html = '<input type="email" name="user_email">'
        tc.assertHasAttr(html, "input", "type", "email")
        tc.assertHasAttr(html, "input", "name")
        with pytest.raises(AssertionError):
            tc.assertHasAttr(html, "input", "type", "password")


# ── generate page CLI ──


class TestGeneratePageCLI:
    def test_command_registered(self):
        from typer.testing import CliRunner
        from mangoflow.cli import app

        runner = CliRunner()
        result = runner.invoke(app, ["generate", "page", "--help"])
        assert result.exit_code == 0

    def test_creates_page(self, tmp_path, monkeypatch):
        from mangoflow.cli.generate import generate_page

        monkeypatch.chdir(tmp_path)
        generate_page("about")
        assert (tmp_path / "pages" / "about.html").is_file()
        content = (tmp_path / "pages" / "about.html").read_text()
        assert "About" in content
