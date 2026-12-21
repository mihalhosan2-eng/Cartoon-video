"""Bengali text rendering: HarfBuzz shaping + FreeType glyph rasterization -> PIL images."""
import ctypes.util
import glob


def _load_freetype():
    candidates = glob.glob("/home/appuser/.local/lib/python3.12/site-packages/pillow.libs/libfreetype-*.so*")
    if not candidates:
        candidates = glob.glob("/usr/lib/x86_64-linux-gnu/libfreetype.so*")
    path = candidates[0]
    original = ctypes.util.find_library

    def patched(name):
        if name == "freetype":
            return path
        return original(name)

    ctypes.util.find_library = patched


_load_freetype()

import freetype  # noqa: E402
import uharfbuzz as hb  # noqa: E402
from PIL import Image  # noqa: E402


class BengaliRenderer:
    def __init__(self, font_path):
        self.font_path = font_path
        blob = hb.Blob.from_file_path(font_path)
        self.hb_face = hb.Face(blob)
        self.hb_font = hb.Font(self.hb_face)
        self.ft_face = freetype.Face(font_path)

    def shape(self, text, size):
        """Shape text; return (glyphs, advance_width). glyphs: (gid, x, y) pixels, y down-positive."""
        size = int(round(size))
        self.hb_font.scale = (size * 64, size * 64)
        self.ft_face.set_pixel_sizes(0, size)
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, {"kern": True, "liga": True})
        glyphs = []
        pen_x = 0.0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            glyphs.append((info.codepoint,
                           pen_x + pos.x_offset / 64.0,
                           -pos.y_offset / 64.0))
            pen_x += pos.x_advance / 64.0
        return glyphs, pen_x

    def metrics(self, size):
        self.ft_face.set_pixel_sizes(0, int(round(size)))
        asc = self.ft_face.size.ascender / 64.0
        desc = self.ft_face.size.descender / 64.0
        return asc, desc

    def text_size(self, text, size):
        _, width = self.shape(text, size)
        asc, desc = self.metrics(size)
        return width, asc - desc

    def render_line(self, text, size, color=(255, 255, 255, 255)):
        glyphs, width = self.shape(text, size)
        asc, desc = self.metrics(size)
        pad_x = int(size * 0.3) + 2
        pad_top = int(size * 0.6) + 2
        pad_bottom = int(size * 0.3) + 2
        baseline = asc + pad_top
        w = int(width) + 2 * pad_x + 2
        h = int(asc - desc) + pad_top + pad_bottom + 2
        img = Image.new("RGBA", (max(1, w), max(1, h)), (0, 0, 0, 0))
        for gid, x, y in glyphs:
            self.ft_face.load_glyph(gid, freetype.FT_LOAD_RENDER)
            slot = self.ft_face.glyph
            bm = slot.bitmap
            if bm.width == 0 or bm.rows == 0:
                continue
            data = bytes(bytearray(bm.buffer))
            mask = Image.frombytes("L", (bm.width, bm.rows), data, "raw", "L", bm.pitch, 1)
            glyph_img = Image.new("RGBA", (bm.width, bm.rows), color)
            glyph_img.putalpha(mask)
            gx = pad_x + int(round(x)) + slot.bitmap_left
            gy = int(round(baseline - slot.bitmap_top + y))
            img.paste(glyph_img, (gx, gy), glyph_img)
        return img, width, h
