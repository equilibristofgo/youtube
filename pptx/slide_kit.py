#!/usr/bin/env python3
"""
slide_kit.py — Motor reutilizable para programar presentaciones .pptx nativas (16:9).

Soporta:
  - Temas y estilos extraídos en YAML (`themes/*.yaml`) + sobrescritura inline (`style:`)
    con cálculo automático de tintes suaves (`*_soft`) y contraste de texto.
  - Índice superior de bloques OPCIONAL (reflujo vertical automático cuando no se usa).
  - 13 layouts nativos 100% editables en LibreOffice Impress / PowerPoint.
"""

from __future__ import annotations

import copy
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Sequence

import yaml
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.slide import Slide
from pptx.util import Inches, Pt


FONT_SANS = "Liberation Sans"
FONT_MONO = "DejaVu Sans Mono"

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.500
MARGIN_X_IN = 0.650
CONTENT_W_IN = SLIDE_W_IN - (2 * MARGIN_X_IN)  # 12.033"

THEMES_DIR = Path(__file__).resolve().parent / "themes"

CODE_KEYWORDS = {
    "package", "import", "func", "return", "if", "else", "for", "range", "var",
    "const", "type", "struct", "interface", "go", "chan", "select", "defer",
    "def", "class", "from", "async", "await", "yield", "try", "except", "with",
    "export", "default", "let", "true", "false", "nil", "None", "True", "False",
}


def rgb(hex_color: str) -> RGBColor:
    """Convierte '#RRGGBB' o 'RRGGBB' en RGBColor de python-pptx."""
    clean = hex_color.strip().lstrip("#")
    return RGBColor(int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16))


def _luminance(c: RGBColor) -> float:
    return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) / 255.0


def _blend_rgb(bg: RGBColor, fg: RGBColor, alpha: float | None = None) -> RGBColor:
    """Mezcla `fg` sobre `bg` para generar fondos suaves armónicos automáticamente."""
    if alpha is None:
        alpha = 0.13 if _luminance(bg) > 0.5 else 0.18
    r = int(round(bg[0] * (1.0 - alpha) + fg[0] * alpha))
    g = int(round(bg[1] * (1.0 - alpha) + fg[1] * alpha))
    b = int(round(bg[2] * (1.0 - alpha) + fg[2] * alpha))
    return RGBColor(max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))


def _contrast_text(solid: RGBColor) -> RGBColor:
    """Elige texto oscuro o blanco según la luminancia del color de fondo sólido."""
    return rgb("#090D16") if _luminance(solid) > 0.56 else rgb("#FFFFFF")


@dataclass(frozen=True)
class Theme:
    """Sistema completo de diseño: colores, tipografías, geometría y estilo IDE."""

    name: str
    bg: RGBColor
    surface: RGBColor
    surface_alt: RGBColor
    border: RGBColor
    text: RGBColor
    muted: RGBColor
    accent: RGBColor
    accent_soft: RGBColor
    accent_text_on_solid: RGBColor
    secondary: RGBColor
    secondary_soft: RGBColor
    warning: RGBColor
    warning_soft: RGBColor
    purple: RGBColor
    purple_soft: RGBColor
    # Tipografías
    font_heading: str = FONT_SANS
    font_sans: str = FONT_SANS
    font_mono: str = FONT_MONO
    # Geometría y estilo visual
    card_radius: float = 0.11
    pill_radius: float = 0.08
    border_pt: float = 1.0
    top_accent_bar: bool = True
    bullet_symbol: str = "▸ "
    # Ventana de código IDE
    ide_bg: RGBColor = field(default_factory=lambda: rgb("#0B0F17"))
    ide_header: RGBColor = field(default_factory=lambda: rgb("#161D2A"))
    ide_border: RGBColor = field(default_factory=lambda: rgb("#30363D"))
    ide_text: RGBColor = field(default_factory=lambda: rgb("#E6EDF3"))
    ide_muted: RGBColor = field(default_factory=lambda: rgb("#6E7681"))
    ide_keyword: RGBColor = field(default_factory=lambda: rgb("#FF7B72"))
    ide_string: RGBColor = field(default_factory=lambda: rgb("#A5D6FF"))
    ide_comment: RGBColor = field(default_factory=lambda: rgb("#8B949E"))
    ide_highlight: RGBColor = field(default_factory=lambda: rgb("#F59E0B"))


_FALLBACK_THEME_DICTS: dict[str, dict[str, Any]] = {
    "dark": {
        "name": "dark",
        "fonts": {"heading": FONT_SANS, "sans": FONT_SANS, "mono": FONT_MONO},
        "geometry": {
            "card_radius": 0.11,
            "pill_radius": 0.08,
            "border_pt": 1.0,
            "top_accent_bar": True,
            "bullet_symbol": "▸ ",
        },
        "colors": {
            "bg": "#0D1117",
            "surface": "#161B22",
            "surface_alt": "#1F2630",
            "border": "#30363D",
            "text": "#E6EDF3",
            "muted": "#8B949E",
            "accent": "#00ADD8",
            "accent_soft": "#0E2A38",
            "secondary": "#10B981",
            "secondary_soft": "#0D2B24",
            "warning": "#F59E0B",
            "warning_soft": "#2D210E",
            "purple": "#A855F7",
            "purple_soft": "#261638",
        },
    },
    "light": {
        "name": "light",
        "fonts": {"heading": FONT_SANS, "sans": FONT_SANS, "mono": FONT_MONO},
        "geometry": {
            "card_radius": 0.11,
            "pill_radius": 0.08,
            "border_pt": 1.0,
            "top_accent_bar": True,
            "bullet_symbol": "▸ ",
        },
        "colors": {
            "bg": "#F8FAFC",
            "surface": "#FFFFFF",
            "surface_alt": "#F1F5F9",
            "border": "#CBD5E1",
            "text": "#0F172A",
            "muted": "#475569",
            "accent": "#0284C7",
            "accent_soft": "#E0F2FE",
            "secondary": "#059669",
            "secondary_soft": "#D1FAE5",
            "warning": "#D97706",
            "warning_soft": "#FEF3C7",
            "purple": "#7C3AED",
            "purple_soft": "#EDE9FE",
        },
    },
}


def _read_theme_file(path: Path) -> dict[str, Any]:
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        return json.loads(raw)
    return yaml.safe_load(raw) or {}


def _resolve_raw_theme_dict(
    theme_ref: str,
    search_dirs: Sequence[Path] = (),
) -> dict[str, Any]:
    ref = (theme_ref or "dark").strip()
    cand_paths: list[Path] = []
    ref_path = Path(ref)
    if ref_path.suffix.lower() in (".yaml", ".yml", ".json"):
        if ref_path.is_absolute():
            cand_paths.append(ref_path)
        else:
            for d in search_dirs:
                cand_paths.append(d / ref_path)
            cand_paths.append(THEMES_DIR / ref_path)
    else:
        for d in search_dirs:
            cand_paths.append(d / f"{ref}.yaml")
            cand_paths.append(d / "themes" / f"{ref}.yaml")
        cand_paths.append(THEMES_DIR / f"{ref}.yaml")
        cand_paths.append(THEMES_DIR / f"{ref}.yml")

    for p in cand_paths:
        if p.is_file():
            data = _read_theme_file(p)
            base_name = data.get("extends") or data.get("base")
            if base_name and str(base_name) != ref:
                parent = _resolve_raw_theme_dict(str(base_name), search_dirs)
                return _merge_style_dicts(parent, data)
            return data

    fallback_key = "light" if ref.lower() == "light" else "dark"
    return copy.deepcopy(_FALLBACK_THEME_DICTS[fallback_key])


def _merge_style_dicts(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """
    Fusiona un diccionario de tema base con overrides anidados (`colors`, `fonts`,
    `geometry`, `ide`) o atajos planos (`accent: "#FF6B35"`, `card_radius: 0.04`, etc.).
    """
    out = copy.deepcopy(base)
    out.setdefault("fonts", {})
    out.setdefault("geometry", {})
    out.setdefault("colors", {})
    out.setdefault("ide", {})

    if not override:
        return out

    if "name" in override:
        out["name"] = str(override["name"])

    for section in ("fonts", "geometry", "colors", "ide"):
        if isinstance(override.get(section), dict):
            # Si se cambia un color principal sin indicar su *_soft, limpiar el *_soft
            # heredado para que se recalcule armónicamente con el nuevo color.
            if section == "colors":
                for main_k in ("accent", "secondary", "warning", "purple"):
                    soft_k = f"{main_k}_soft"
                    if main_k in override["colors"] and soft_k not in override["colors"]:
                        out["colors"].pop(soft_k, None)
            out[section].update(override[section])

    # Atajos planos cómodos directamente bajo `style:`
    flat_fonts = {
        "font_heading": "heading",
        "heading_font": "heading",
        "font_sans": "sans",
        "body_font": "sans",
        "font_mono": "mono",
        "mono_font": "mono",
    }
    for fk, target_k in flat_fonts.items():
        if fk in override:
            out["fonts"][target_k] = override[fk]

    for gk in ("card_radius", "pill_radius", "border_pt", "top_accent_bar", "bullet_symbol"):
        if gk in override:
            out["geometry"][gk] = override[gk]

    color_keys = (
        "bg", "surface", "surface_alt", "border", "text", "muted",
        "accent", "accent_soft", "secondary", "secondary_soft",
        "warning", "warning_soft", "purple", "purple_soft",
    )
    for ck in color_keys:
        if ck in override:
            if ck in ("accent", "secondary", "warning", "purple") and f"{ck}_soft" not in override:
                out["colors"].pop(f"{ck}_soft", None)
            out["colors"][ck] = override[ck]

    return out


def load_theme(
    theme_ref: str | Theme = "dark",
    style_overrides: dict[str, Any] | None = None,
    search_dirs: Sequence[Path] = (),
) -> Theme:
    """Carga un tema por nombre o fichero YAML y aplica overrides opcionales de `style:`."""
    if isinstance(theme_ref, Theme) and not style_overrides:
        return theme_ref

    ref_name = theme_ref.name if isinstance(theme_ref, Theme) else str(theme_ref or "dark")
    if style_overrides and ("base" in style_overrides or "extends" in style_overrides):
        if ref_name == "dark" and not theme_ref:
            ref_name = str(style_overrides.get("base") or style_overrides.get("extends"))

    raw = _resolve_raw_theme_dict(ref_name, search_dirs=search_dirs)
    if style_overrides:
        raw = _merge_style_dicts(raw, style_overrides)

    c = raw.get("colors", {})
    f = raw.get("fonts", {})
    g = raw.get("geometry", {})
    ide = raw.get("ide", {})

    bg_c = rgb(c.get("bg", "#0D1117"))
    accent_c = rgb(c.get("accent", "#00ADD8"))
    sec_c = rgb(c.get("secondary", "#10B981"))
    warn_c = rgb(c.get("warning", "#F59E0B"))
    purp_c = rgb(c.get("purple", "#A855F7"))

    accent_soft = rgb(c["accent_soft"]) if "accent_soft" in c else _blend_rgb(bg_c, accent_c)
    sec_soft = rgb(c["secondary_soft"]) if "secondary_soft" in c else _blend_rgb(bg_c, sec_c)
    warn_soft = rgb(c["warning_soft"]) if "warning_soft" in c else _blend_rgb(bg_c, warn_c)
    purp_soft = rgb(c["purple_soft"]) if "purple_soft" in c else _blend_rgb(bg_c, purp_c)

    on_solid = (
        rgb(c["accent_text_on_solid"])
        if "accent_text_on_solid" in c
        else _contrast_text(accent_c)
    )

    sans_name = str(f.get("sans", FONT_SANS))
    heading_name = str(f.get("heading", sans_name))
    mono_name = str(f.get("mono", FONT_MONO))

    bullet_sym = str(g.get("bullet_symbol", "▸ "))
    if bullet_sym and not bullet_sym.endswith(" "):
        bullet_sym += " "

    return Theme(
        name=str(raw.get("name", ref_name)),
        bg=bg_c,
        surface=rgb(c.get("surface", "#161B22")),
        surface_alt=rgb(c.get("surface_alt", "#1F2630")),
        border=rgb(c.get("border", "#30363D")),
        text=rgb(c.get("text", "#E6EDF3")),
        muted=rgb(c.get("muted", "#8B949E")),
        accent=accent_c,
        accent_soft=accent_soft,
        accent_text_on_solid=on_solid,
        secondary=sec_c,
        secondary_soft=sec_soft,
        warning=warn_c,
        warning_soft=warn_soft,
        purple=purp_c,
        purple_soft=purp_soft,
        font_heading=heading_name,
        font_sans=sans_name,
        font_mono=mono_name,
        card_radius=float(g.get("card_radius", 0.11)),
        pill_radius=float(g.get("pill_radius", 0.08)),
        border_pt=float(g.get("border_pt", 1.0)),
        top_accent_bar=bool(g.get("top_accent_bar", True)),
        bullet_symbol=bullet_sym,
        ide_bg=rgb(ide.get("bg", "#0B0F17")),
        ide_header=rgb(ide.get("header", "#161D2A")),
        ide_border=rgb(ide.get("border", "#30363D")),
        ide_text=rgb(ide.get("text", "#E6EDF3")),
        ide_muted=rgb(ide.get("muted", "#6E7681")),
        ide_keyword=rgb(ide.get("keyword", "#FF7B72")),
        ide_string=rgb(ide.get("string", "#A5D6FF")),
        ide_comment=rgb(ide.get("comment", "#8B949E")),
        ide_highlight=rgb(ide.get("highlight", "#F59E0B")),
    )


def list_available_themes() -> list[str]:
    names = {"dark", "light"}
    if THEMES_DIR.is_dir():
        for p in THEMES_DIR.glob("*.y*ml"):
            names.add(p.stem)
    return sorted(names)


# Compatibilidad directa con scripts previos que importen THEMES
THEMES: dict[str, Theme] = {
    "dark": load_theme("dark"),
    "light": load_theme("light"),
}


@dataclass(frozen=True)
class BlockDef:
    """Define un bloque del índice persistente (opcional) de la presentación."""

    code: str
    period: str
    short_title: str
    summary: Sequence[str] = field(default_factory=tuple)


BulletItem = str | tuple[str, str] | list[str]


class SlideDeck:
    """Constructor de alto nivel para presentaciones con o sin índice de bloques."""

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        author: str = "Equipo",
        footer_label: str = "",
        blocks: Sequence[BlockDef] = (),
        theme: str | Theme = "dark",
        style_overrides: dict[str, Any] | None = None,
        search_dirs: Sequence[Path] = (),
        reserve_pip: bool = False,
    ) -> None:
        self.prs = Presentation()
        self.prs.slide_width = Inches(SLIDE_W_IN)
        self.prs.slide_height = Inches(SLIDE_H_IN)

        self.prs.core_properties.title = title
        self.prs.core_properties.subject = subtitle
        self.prs.core_properties.author = author

        self.title = title
        self.subtitle = subtitle
        self.footer_label = footer_label or title.upper()
        self.blocks = list(blocks)
        self.theme = load_theme(theme, style_overrides=style_overrides, search_dirs=search_dirs)
        self.reserve_pip = reserve_pip
        self._slides_meta: list[tuple[Slide, bool]] = []
        self.last_body_top: float = 2.20

    # ------------------------------------------------------------------
    # Resolución semántica de colores
    # ------------------------------------------------------------------

    def tone_color(self, tone: str | None) -> RGBColor:
        t = (tone or "cyan").lower().strip()
        if t in ("emerald", "green", "secondary", "success"):
            return self.theme.secondary
        if t in ("amber", "warning", "orange", "gold"):
            return self.theme.warning
        if t in ("purple", "violet", "magenta"):
            return self.theme.purple
        if t.startswith("#") and len(t) == 7:
            return rgb(t)
        return self.theme.accent

    def tone_soft(self, tone: str | None) -> RGBColor:
        t = (tone or "cyan").lower().strip()
        if t in ("emerald", "green", "secondary", "success"):
            return self.theme.secondary_soft
        if t in ("amber", "warning", "orange", "gold"):
            return self.theme.warning_soft
        if t in ("purple", "violet", "magenta"):
            return self.theme.purple_soft
        if t.startswith("#") and len(t) == 7:
            return _blend_rgb(self.theme.bg, rgb(t))
        return self.theme.accent_soft

    # ------------------------------------------------------------------
    # Primitivas geométricas y tipográficas seguras para LibreOffice
    # ------------------------------------------------------------------

    def _apply_background(self, slide: Slide) -> None:
        bg = slide.background
        fill = bg.fill
        fill.solid()
        fill.fore_color.rgb = self.theme.bg

        bg_rect = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE,
            Inches(0),
            Inches(0),
            Inches(SLIDE_W_IN),
            Inches(SLIDE_H_IN),
        )
        bg_rect.shadow.inherit = False
        bg_rect.fill.solid()
        bg_rect.fill.fore_color.rgb = self.theme.bg
        bg_rect.line.fill.background()

    def add_box(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        fill_color: RGBColor | None = None,
        border_color: RGBColor | None = None,
        border_pt: float | None = None,
        radius_in: float | None = None,
    ):
        rad = self.theme.card_radius if radius_in is None else radius_in
        b_pt = self.theme.border_pt if border_pt is None else border_pt

        shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rad > 0 else MSO_SHAPE.RECTANGLE
        shape = slide.shapes.add_shape(
            shape_type, Inches(x), Inches(y), Inches(w), Inches(h)
        )
        shape.shadow.inherit = False
        if rad > 0:
            shorter = max(0.05, min(w, h))
            shape.adjustments[0] = min(0.48, rad / shorter)

        if fill_color is None:
            shape.fill.background()
        else:
            shape.fill.solid()
            shape.fill.fore_color.rgb = fill_color

        if border_color is None or b_pt <= 0:
            shape.line.fill.background()
        else:
            shape.line.color.rgb = border_color
            shape.line.width = Pt(b_pt)

        return shape

    def add_text(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        text: str,
        font_size: float = 14,
        color: RGBColor | None = None,
        bold: bool = False,
        italic: bool = False,
        font_name: str | None = None,
        align: PP_ALIGN = PP_ALIGN.LEFT,
        valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
    ):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.02)
        tf.margin_right = Inches(0.02)
        tf.margin_top = Inches(0.01)
        tf.margin_bottom = Inches(0.01)
        tf.vertical_anchor = valign

        p = tf.paragraphs[0]
        p.alignment = align
        run = p.add_run()
        run.text = text
        run.font.name = font_name or self.theme.font_sans
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color or self.theme.text
        return tb

    def add_pill(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        text: str,
        fill_color: RGBColor,
        text_color: RGBColor | None = None,
        border_color: RGBColor | None = None,
        font_size: float = 9.5,
        font_name: str | None = None,
        bold: bool = True,
        radius_in: float | None = None,
    ):
        rad = self.theme.pill_radius if radius_in is None else radius_in
        box = self.add_box(
            slide,
            x,
            y,
            w,
            h,
            fill_color=fill_color,
            border_color=border_color,
            border_pt=self.theme.border_pt if border_color else 0.0,
            radius_in=rad,
        )
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.06)
        tf.margin_right = Inches(0.06)
        tf.margin_top = Inches(0.02)
        tf.margin_bottom = Inches(0.02)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE

        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = text
        run.font.name = font_name or self.theme.font_mono
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = text_color or _contrast_text(fill_color)
        return box

    def add_arrow(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        fill_color: RGBColor | None = None,
        bidirectional: bool = False,
    ):
        kind = MSO_SHAPE.LEFT_RIGHT_ARROW if bidirectional else MSO_SHAPE.RIGHT_ARROW
        arr = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
        arr.shadow.inherit = False
        arr.fill.solid()
        arr.fill.fore_color.rgb = fill_color or self.theme.accent
        arr.line.fill.background()
        return arr

    def set_notes(self, slide: Slide, notes_text: str) -> None:
        if not notes_text:
            return
        notes_slide = slide.notes_slide
        tf = notes_slide.notes_text_frame
        tf.text = notes_text.strip()

    # ------------------------------------------------------------------
    # Estructura de diapositivas (con bloques opcionales)
    # ------------------------------------------------------------------

    def new_blank_slide(self, show_footer: bool = True) -> Slide:
        blank_layout = self.prs.slide_layouts[6]
        slide = self.prs.slides.add_slide(blank_layout)
        self._apply_background(slide)
        self._slides_meta.append((slide, show_footer))
        return slide

    def draw_block_index_bar(self, slide: Slide, active_block_idx: int) -> None:
        if not self.blocks:
            return

        n = len(self.blocks)
        gap = 0.11
        pill_w = (CONTENT_W_IN - gap * (n - 1)) / n
        y = 0.28
        h = 0.52

        for idx, blk in enumerate(self.blocks):
            x = MARGIN_X_IN + idx * (pill_w + gap)
            is_active = idx == active_block_idx
            is_past = active_block_idx >= 0 and idx < active_block_idx

            if is_active:
                fill_c = self.theme.accent_soft
                border_c = self.theme.accent
                border_w = max(1.5, self.theme.border_pt * 1.6)
                top_txt_c = self.theme.accent
                bot_txt_c = self.theme.text
            elif is_past:
                fill_c = self.theme.surface
                border_c = self.theme.secondary
                border_w = self.theme.border_pt
                top_txt_c = self.theme.secondary
                bot_txt_c = self.theme.text
            else:
                fill_c = self.theme.surface
                border_c = self.theme.border
                border_w = max(0.75, self.theme.border_pt * 0.85)
                top_txt_c = self.theme.muted
                bot_txt_c = self.theme.muted

            box = self.add_box(
                slide,
                x,
                y,
                pill_w,
                h,
                fill_color=fill_c,
                border_color=border_c,
                border_pt=border_w,
                radius_in=self.theme.pill_radius,
            )

            if is_active:
                self.add_box(
                    slide,
                    x + 0.10,
                    y + h - 0.05,
                    pill_w - 0.20,
                    0.04,
                    fill_color=self.theme.accent,
                    border_color=None,
                    radius_in=0.02,
                )

            tf = box.text_frame
            tf.word_wrap = True
            tf.margin_left = Inches(0.08)
            tf.margin_right = Inches(0.08)
            tf.margin_top = Inches(0.04)
            tf.margin_bottom = Inches(0.04)
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE

            p1 = tf.paragraphs[0]
            p1.alignment = PP_ALIGN.LEFT
            r1 = p1.add_run()
            prefix = "✓ " if is_past else ""
            top_lbl = f"{blk.code} · {blk.period}" if blk.period else blk.code
            r1.text = f"{prefix}{top_lbl}"
            r1.font.name = self.theme.font_mono
            r1.font.size = Pt(8.0)
            r1.font.bold = True
            r1.font.color.rgb = top_txt_c

            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.LEFT
            p2.space_before = Pt(1)
            r2 = p2.add_run()
            r2.text = blk.short_title
            r2.font.name = self.theme.font_sans
            r2.font.size = Pt(9.5)
            r2.font.bold = is_active
            r2.font.color.rgb = bot_txt_c

    def add_content_slide(
        self,
        active_block_idx: int | None = None,
        kicker: str = "",
        title: str = "",
        subtitle: str = "",
        notes: str = "",
        show_blocks: bool | None = None,
    ) -> Slide:
        slide = self.new_blank_slide(show_footer=True)

        use_blocks = bool(self.blocks) and (
            show_blocks if show_blocks is not None else (active_block_idx is not None)
        )

        if use_blocks:
            self.draw_block_index_bar(slide, active_block_idx if active_block_idx is not None else -1)
            y_cursor = 0.96
        else:
            y_cursor = 0.44

        if kicker:
            self.add_text(
                slide,
                MARGIN_X_IN,
                y_cursor,
                CONTENT_W_IN,
                0.26,
                kicker.upper(),
                font_size=9.5,
                color=self.theme.accent,
                bold=True,
                font_name=self.theme.font_mono,
            )
            y_cursor += 0.24

        if title:
            self.add_text(
                slide,
                MARGIN_X_IN,
                y_cursor,
                CONTENT_W_IN,
                0.48,
                title,
                font_size=23.5 if not use_blocks else 23.0,
                color=self.theme.text,
                bold=True,
                font_name=self.theme.font_heading,
            )
            y_cursor += 0.48

        if subtitle:
            self.add_text(
                slide,
                MARGIN_X_IN,
                y_cursor,
                CONTENT_W_IN,
                0.34,
                subtitle,
                font_size=12.5,
                color=self.theme.muted,
                font_name=self.theme.font_sans,
            )
            y_cursor += 0.36

        self.last_body_top = max(y_cursor + 0.14, 2.20 if use_blocks else 1.66)

        if self.reserve_pip:
            self._draw_pip_frame(slide)

        if notes:
            self.set_notes(slide, notes)
        return slide

    # ------------------------------------------------------------------
    # Portadas y Separadores de Sección
    # ------------------------------------------------------------------

    def add_cover_roadmap_slide(
        self,
        kicker: str,
        transversal_badge: str = "",
        transversal_steps: Sequence[str] = (),
        notes: str = "",
    ) -> Slide:
        slide = self.new_blank_slide(show_footer=True)

        pill_w = min(6.2, max(3.6, len(kicker) * 0.115 + 0.55))
        self.add_pill(
            slide,
            MARGIN_X_IN,
            0.45,
            pill_w,
            0.34,
            kicker.upper(),
            fill_color=self.theme.accent_soft,
            text_color=self.theme.accent,
            border_color=self.theme.accent,
            font_size=8.8,
        )

        self.add_text(
            slide,
            MARGIN_X_IN,
            0.92,
            CONTENT_W_IN,
            0.62,
            self.title,
            font_size=28,
            color=self.theme.text,
            bold=True,
            font_name=self.theme.font_heading,
        )
        if self.subtitle:
            self.add_text(
                slide,
                MARGIN_X_IN,
                1.56,
                CONTENT_W_IN,
                0.42,
                self.subtitle,
                font_size=13.5,
                color=self.theme.muted,
            )

        has_transversal = bool(transversal_badge or transversal_steps)
        if self.blocks:
            n = len(self.blocks)
            gap = 0.13
            card_w = (CONTENT_W_IN - gap * (n - 1)) / n
            card_y = 2.22
            card_h = 3.35 if has_transversal else 4.55

            palette_cycle = [
                self.theme.secondary,
                self.theme.accent,
                self.theme.accent,
                self.theme.warning,
                self.theme.purple,
                self.theme.secondary,
            ]

            for idx, blk in enumerate(self.blocks):
                cx = MARGIN_X_IN + idx * (card_w + gap)
                col_accent = palette_cycle[idx % len(palette_cycle)]
                badge_lbl = f"{blk.code} · {blk.period}" if blk.period else blk.code
                self.add_card(
                    slide,
                    cx,
                    card_y,
                    card_w,
                    card_h,
                    title=blk.short_title,
                    bullets=blk.summary,
                    badge=badge_lbl,
                    accent_color=col_accent,
                    bullet_font_size=9.8,
                    title_font_size=12.5,
                )

        if has_transversal:
            bar_y = 5.80
            bar_h = 1.10
            self.add_box(
                slide,
                MARGIN_X_IN,
                bar_y,
                CONTENT_W_IN,
                bar_h,
                fill_color=self.theme.surface_alt,
                border_color=self.theme.warning,
                border_pt=max(1.1, self.theme.border_pt * 1.2),
            )
            self.add_text(
                slide,
                MARGIN_X_IN + 0.20,
                bar_y + 0.10,
                CONTENT_W_IN - 0.40,
                0.26,
                transversal_badge.upper(),
                font_size=9.0,
                color=self.theme.warning,
                bold=True,
                font_name=self.theme.font_mono,
            )

            if transversal_steps:
                m = len(transversal_steps)
                inner_x = MARGIN_X_IN + 0.20
                avail_w = CONTENT_W_IN - 0.40
                arrow_space = 0.24
                step_w = (avail_w - arrow_space * (m - 1)) / m
                step_y = bar_y + 0.42
                step_h = 0.54

                for i, label in enumerate(transversal_steps):
                    sx = inner_x + i * (step_w + arrow_space)
                    self.add_pill(
                        slide,
                        sx,
                        step_y,
                        step_w,
                        step_h,
                        label,
                        fill_color=self.theme.surface,
                        text_color=self.theme.text,
                        border_color=self.theme.border,
                        font_size=9.2,
                        font_name=self.theme.font_sans,
                        bold=(i == m - 2 or i == m - 1),
                    )
                    if i < m - 1:
                        self.add_text(
                            slide,
                            sx + step_w,
                            step_y,
                            arrow_space,
                            step_h,
                            "→",
                            font_size=13,
                            color=self.theme.warning,
                            bold=True,
                            align=PP_ALIGN.CENTER,
                            valign=MSO_ANCHOR.MIDDLE,
                        )

        if notes:
            self.set_notes(slide, notes)
        return slide

    def add_cover_hero_slide(
        self,
        kicker: str = "",
        tags: Sequence[str] = (),
        stats: Sequence[dict] = (),
        notes: str = "",
    ) -> Slide:
        slide = self.new_blank_slide(show_footer=True)

        self.add_box(
            slide,
            MARGIN_X_IN,
            1.15,
            0.10,
            2.55,
            fill_color=self.theme.accent,
            border_color=None,
            radius_in=min(0.04, self.theme.card_radius),
        )

        tx = MARGIN_X_IN + 0.34
        tw = CONTENT_W_IN - 0.34

        if kicker:
            self.add_text(
                slide,
                tx,
                1.15,
                tw,
                0.30,
                kicker.upper(),
                font_size=10.5,
                color=self.theme.accent,
                bold=True,
                font_name=self.theme.font_mono,
            )

        self.add_text(
            slide,
            tx,
            1.52,
            tw,
            1.25,
            self.title,
            font_size=34,
            color=self.theme.text,
            bold=True,
            font_name=self.theme.font_heading,
        )

        if self.subtitle:
            self.add_text(
                slide,
                tx,
                2.82,
                tw,
                0.65,
                self.subtitle,
                font_size=15,
                color=self.theme.muted,
            )

        if tags:
            cx = tx
            for tg in tags:
                pw = max(1.4, len(tg) * 0.11 + 0.42)
                self.add_pill(
                    slide,
                    cx,
                    3.68,
                    pw,
                    0.38,
                    tg,
                    fill_color=self.theme.surface_alt,
                    text_color=self.theme.accent,
                    border_color=self.theme.border,
                    font_size=9.2,
                )
                cx += pw + 0.14

        if stats:
            n = len(stats)
            gap = 0.22
            sw = (CONTENT_W_IN - gap * (n - 1)) / n
            for i, st in enumerate(stats):
                self.add_stat_box(
                    slide,
                    MARGIN_X_IN + i * (sw + gap),
                    4.75,
                    sw,
                    1.65,
                    kicker=st.get("kicker", ""),
                    value=str(st.get("value", "")),
                    caption=st.get("caption", ""),
                    accent_color=self.tone_color(st.get("tone")),
                )

        if notes:
            self.set_notes(slide, notes)
        return slide

    def add_section_divider_slide(
        self,
        number_label: str,
        kicker: str,
        title: str,
        subtitle: str = "",
        tags: Sequence[str] = (),
        accent_color: RGBColor | None = None,
        notes: str = "",
    ) -> Slide:
        slide = self.new_blank_slide(show_footer=True)
        accent = accent_color or self.theme.accent

        self.add_box(
            slide,
            MARGIN_X_IN,
            1.35,
            CONTENT_W_IN,
            4.85,
            fill_color=self.theme.surface,
            border_color=accent,
            border_pt=max(1.4, self.theme.border_pt * 1.4),
        )

        num_box_w = 2.65
        self.add_box(
            slide,
            MARGIN_X_IN + 0.35,
            1.75,
            num_box_w,
            4.05,
            fill_color=self.theme.surface_alt,
            border_color=self.theme.border,
        )
        self.add_text(
            slide,
            MARGIN_X_IN + 0.35,
            1.75,
            num_box_w,
            4.05,
            number_label,
            font_size=68,
            color=accent,
            bold=True,
            font_name=self.theme.font_mono,
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

        rx = MARGIN_X_IN + 0.35 + num_box_w + 0.45
        rw = CONTENT_W_IN - (0.35 + num_box_w + 0.45 + 0.40)

        if kicker:
            self.add_text(
                slide,
                rx,
                2.05,
                rw,
                0.30,
                kicker.upper(),
                font_size=10.5,
                color=accent,
                bold=True,
                font_name=self.theme.font_mono,
            )

        self.add_text(
            slide,
            rx,
            2.42,
            rw,
            1.15,
            title,
            font_size=30,
            color=self.theme.text,
            bold=True,
            font_name=self.theme.font_heading,
        )

        if subtitle:
            self.add_text(
                slide,
                rx,
                3.65,
                rw,
                0.85,
                subtitle,
                font_size=14,
                color=self.theme.muted,
            )

        if tags:
            cx = rx
            for tg in tags:
                pw = min(rw, max(1.35, len(tg) * 0.105 + 0.40))
                if cx + pw > MARGIN_X_IN + CONTENT_W_IN - 0.35:
                    break
                self.add_pill(
                    slide,
                    cx,
                    4.85,
                    pw,
                    0.40,
                    tg,
                    fill_color=self.theme.surface_alt,
                    text_color=self.theme.text,
                    border_color=accent,
                    font_size=9.2,
                    font_name=self.theme.font_sans,
                )
                cx += pw + 0.14

        if notes:
            self.set_notes(slide, notes)
        return slide

    # ------------------------------------------------------------------
    # Tarjetas, KPIs y Callouts
    # ------------------------------------------------------------------

    def add_card(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        bullets: Iterable[BulletItem] = (),
        badge: str = "",
        accent_color: RGBColor | None = None,
        fill_color: RGBColor | None = None,
        bullet_font_size: float = 11.5,
        title_font_size: float = 14.5,
    ):
        accent = accent_color or self.theme.accent
        surface = fill_color or self.theme.surface

        card = self.add_box(
            slide,
            x,
            y,
            w,
            h,
            fill_color=surface,
            border_color=self.theme.border,
        )

        if self.theme.top_accent_bar:
            inset = min(0.14, max(0.0, self.theme.card_radius * 1.2))
            self.add_box(
                slide,
                x + inset,
                y,
                w - 2 * inset,
                0.05,
                fill_color=accent,
                border_color=None,
                radius_in=min(0.02, self.theme.card_radius),
            )

        compact = h < 2.15
        inner_x = x + 0.20
        inner_w = w - 0.40
        cursor_y = y + (0.13 if compact else 0.16)

        if badge:
            self.add_text(
                slide,
                inner_x,
                cursor_y,
                inner_w,
                0.22,
                badge.upper(),
                font_size=8.5,
                color=accent,
                bold=True,
                font_name=self.theme.font_mono,
            )
            cursor_y += 0.21 if compact else 0.24

        self.add_text(
            slide,
            inner_x,
            cursor_y,
            inner_w,
            0.35 if compact else 0.38,
            title,
            font_size=title_font_size,
            color=self.theme.text,
            bold=True,
            font_name=self.theme.font_heading,
        )
        cursor_y += 0.35 if compact else 0.42

        bullets_list = list(bullets)
        if bullets_list:
            rem_h = max(0.35, (y + h) - cursor_y - 0.10)
            tb = slide.shapes.add_textbox(
                Inches(inner_x), Inches(cursor_y), Inches(inner_w), Inches(rem_h)
            )
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = Inches(0.01)
            tf.margin_right = Inches(0.01)
            tf.margin_top = Inches(0.01)
            tf.margin_bottom = Inches(0.01)
            tf.vertical_anchor = MSO_ANCHOR.TOP

            for idx, item in enumerate(bullets_list):
                p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
                p.alignment = PP_ALIGN.LEFT
                p.space_before = Pt(0 if idx == 0 else (4 if compact else 6))
                p.line_spacing = 1.12 if compact else 1.15

                r_dot = p.add_run()
                r_dot.text = self.theme.bullet_symbol
                r_dot.font.name = self.theme.font_sans
                r_dot.font.size = Pt(bullet_font_size)
                r_dot.font.bold = True
                r_dot.font.color.rgb = accent

                if isinstance(item, (tuple, list)) and len(item) >= 2:
                    lead, rest = str(item[0]), str(item[1])
                    r_lead = p.add_run()
                    r_lead.text = lead + (" " if rest else "")
                    r_lead.font.name = self.theme.font_sans
                    r_lead.font.size = Pt(bullet_font_size)
                    r_lead.font.bold = True
                    r_lead.font.color.rgb = self.theme.text

                    if rest:
                        r_body = p.add_run()
                        r_body.text = rest
                        r_body.font.name = self.theme.font_sans
                        r_body.font.size = Pt(bullet_font_size)
                        r_body.font.color.rgb = self.theme.muted
                else:
                    r_body = p.add_run()
                    r_body.text = str(item)
                    r_body.font.name = self.theme.font_sans
                    r_body.font.size = Pt(bullet_font_size)
                    r_body.font.color.rgb = self.theme.text

        return card

    def add_stat_box(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        kicker: str,
        value: str,
        caption: str = "",
        accent_color: RGBColor | None = None,
        value_font_size: float = 20.0,
    ):
        accent = accent_color or self.theme.accent
        box = self.add_box(
            slide,
            x,
            y,
            w,
            h,
            fill_color=self.theme.surface_alt,
            border_color=accent,
            border_pt=max(1.2, self.theme.border_pt * 1.3),
        )
        self.add_text(
            slide,
            x + 0.16,
            y + 0.10,
            w - 0.32,
            0.22,
            kicker.upper(),
            font_size=8.2,
            color=accent,
            bold=True,
            font_name=self.theme.font_mono,
        )
        self.add_text(
            slide,
            x + 0.16,
            y + 0.32,
            w - 0.32,
            0.44,
            value,
            font_size=value_font_size,
            color=self.theme.text,
            bold=True,
            font_name=self.theme.font_mono,
        )
        if caption:
            rem_h = max(0.24, h - 0.80)
            self.add_text(
                slide,
                x + 0.16,
                y + 0.76,
                w - 0.32,
                rem_h,
                caption,
                font_size=10.0,
                color=self.theme.muted,
            )
        return box

    def add_callout_bar(
        self,
        slide: Slide,
        badge_text: str,
        message: str,
        y: float = 6.14,
        h: float = 0.80,
        accent_color: RGBColor | None = None,
        soft_fill: RGBColor | None = None,
    ) -> None:
        accent = accent_color or self.theme.warning
        bg_soft = soft_fill or _blend_rgb(self.theme.bg, accent)

        w = CONTENT_W_IN - (2.75 if self.reserve_pip else 0.0)
        self.add_box(
            slide,
            MARGIN_X_IN,
            y,
            w,
            h,
            fill_color=bg_soft,
            border_color=accent,
            border_pt=max(1.2, self.theme.border_pt * 1.2),
        )

        pill_w = 2.25
        self.add_pill(
            slide,
            MARGIN_X_IN + 0.16,
            y + (h - 0.46) / 2,
            pill_w,
            0.46,
            badge_text,
            fill_color=accent,
            text_color=_contrast_text(accent),
            font_size=8.8,
            font_name=self.theme.font_mono,
            bold=True,
        )

        text_x = MARGIN_X_IN + 0.16 + pill_w + 0.18
        text_w = w - (0.16 + pill_w + 0.18 + 0.18)
        self.add_text(
            slide,
            text_x,
            y + 0.08,
            text_w,
            h - 0.16,
            message,
            font_size=11.5,
            color=self.theme.text,
            valign=MSO_ANCHOR.MIDDLE,
        )

    # ------------------------------------------------------------------
    # Tablas, Gráficas, Código, Timeline e Imagen
    # ------------------------------------------------------------------

    def add_styled_table(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        headers: Sequence[str],
        rows: Sequence[Sequence[str]],
        highlight_col: int | None = None,
        accent_color: RGBColor | None = None,
    ):
        accent = accent_color or self.theme.accent
        n_rows = len(rows) + 1
        n_cols = len(headers)

        shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
        table = shape.table

        if n_cols >= 3:
            first_w = w * 0.28
            other_w = (w - first_w) / (n_cols - 1)
            table.columns[0].width = Inches(first_w)
            for c in range(1, n_cols):
                table.columns[c].width = Inches(other_w)

        header_h = min(0.56, h / max(2, n_rows))
        body_h = (h - header_h) / max(1, len(rows))
        table.rows[0].height = Inches(header_h)
        for r in range(1, n_rows):
            table.rows[r].height = Inches(body_h)

        hl_soft = _blend_rgb(self.theme.bg, accent)

        for c, h_text in enumerate(headers):
            cell = table.cell(0, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = accent if c == highlight_col else self.theme.surface_alt
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.14)
            cell.margin_right = Inches(0.14)

            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = str(h_text)
            run.font.name = self.theme.font_mono
            run.font.size = Pt(10.5)
            run.font.bold = True
            run.font.color.rgb = _contrast_text(accent) if c == highlight_col else accent

        for r_idx, row_vals in enumerate(rows, start=1):
            for c in range(n_cols):
                val = str(row_vals[c]) if c < len(row_vals) else ""
                cell = table.cell(r_idx, c)
                cell.fill.solid()
                if c == highlight_col:
                    cell.fill.fore_color.rgb = hl_soft
                else:
                    cell.fill.fore_color.rgb = (
                        self.theme.surface if r_idx % 2 == 1 else self.theme.surface_alt
                    )
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.margin_left = Inches(0.14)
                cell.margin_right = Inches(0.14)

                p = cell.text_frame.paragraphs[0]
                p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
                run = p.add_run()
                run.text = val
                run.font.name = self.theme.font_sans
                run.font.size = Pt(11.0)
                run.font.bold = c == 0 or c == highlight_col
                run.font.color.rgb = self.theme.text

        return shape

    def add_native_chart(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        chart_type: str,
        categories: Sequence[str],
        series_list: Sequence[dict],
        title: str = "",
        badge: str = "",
        accent_color: RGBColor | None = None,
    ):
        accent = accent_color or self.theme.accent
        self.add_box(
            slide,
            x,
            y,
            w,
            h,
            fill_color=self.theme.surface,
            border_color=self.theme.border,
        )
        if self.theme.top_accent_bar:
            inset = min(0.14, max(0.0, self.theme.card_radius * 1.2))
            self.add_box(
                slide,
                x + inset,
                y,
                w - 2 * inset,
                0.05,
                fill_color=accent,
                border_color=None,
                radius_in=min(0.02, self.theme.card_radius),
            )

        cy = y + 0.14
        if badge:
            self.add_text(
                slide,
                x + 0.20,
                cy,
                w - 0.40,
                0.22,
                badge.upper(),
                font_size=8.5,
                color=accent,
                bold=True,
                font_name=self.theme.font_mono,
            )
            cy += 0.22
        if title:
            self.add_text(
                slide,
                x + 0.20,
                cy,
                w - 0.40,
                0.34,
                title,
                font_size=14.0,
                color=self.theme.text,
                bold=True,
                font_name=self.theme.font_heading,
            )
            cy += 0.36

        chart_data = CategoryChartData()
        chart_data.categories = [str(c) for c in categories]
        for s in series_list:
            chart_data.add_series(str(s.get("name", "Serie")), [float(v) for v in s.get("values", [])])

        kind_map = {
            "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
            "bar": XL_CHART_TYPE.BAR_CLUSTERED,
            "line": XL_CHART_TYPE.LINE_MARKERS,
            "pie": XL_CHART_TYPE.PIE,
            "doughnut": XL_CHART_TYPE.DOUGHNUT,
        }
        xl_type = kind_map.get(chart_type.lower().strip(), XL_CHART_TYPE.COLUMN_CLUSTERED)

        pad = 0.16
        chart_frame = slide.shapes.add_chart(
            xl_type,
            Inches(x + pad),
            Inches(cy),
            Inches(w - 2 * pad),
            Inches(max(1.2, (y + h) - cy - pad)),
            chart_data,
        )
        chart = chart_frame.chart
        chart.has_title = False

        if len(series_list) > 1 or xl_type in (XL_CHART_TYPE.PIE, XL_CHART_TYPE.DOUGHNUT):
            chart.has_legend = True
            chart.legend.position = XL_LEGEND_POSITION.BOTTOM
            chart.legend.include_in_layout = False
            chart.legend.font.name = self.theme.font_sans
            chart.legend.font.size = Pt(9.5)
            chart.legend.font.color.rgb = self.theme.muted
        else:
            chart.has_legend = False

        if xl_type not in (XL_CHART_TYPE.PIE, XL_CHART_TYPE.DOUGHNUT):
            cat_ax = chart.category_axis
            cat_ax.tick_labels.font.name = self.theme.font_sans
            cat_ax.tick_labels.font.size = Pt(9.5)
            cat_ax.tick_labels.font.color.rgb = self.theme.muted
            cat_ax.format.line.color.rgb = self.theme.border

            val_ax = chart.value_axis
            val_ax.tick_labels.font.name = self.theme.font_mono
            val_ax.tick_labels.font.size = Pt(9.0)
            val_ax.tick_labels.font.color.rgb = self.theme.muted
            val_ax.format.line.fill.background()
            if val_ax.has_major_gridlines:
                val_ax.major_gridlines.format.line.color.rgb = self.theme.border

        palette = [
            self.theme.accent,
            self.theme.secondary,
            self.theme.warning,
            self.theme.purple,
        ]
        for idx, series in enumerate(chart.series):
            s_tone = series_list[idx].get("tone") if idx < len(series_list) else None
            c_rgb = self.tone_color(s_tone) if s_tone else palette[idx % len(palette)]
            if xl_type == XL_CHART_TYPE.LINE_MARKERS:
                series.format.line.color.rgb = c_rgb
                series.format.line.width = Pt(2.5)
            elif xl_type not in (XL_CHART_TYPE.PIE, XL_CHART_TYPE.DOUGHNUT):
                series.format.fill.solid()
                series.format.fill.fore_color.rgb = c_rgb
                series.format.line.fill.background()

        return chart_frame

    def add_code_window(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        code: str,
        filename: str = "snippet.go",
        highlight_lines: Sequence[int] = (),
        font_size: float = 10.2,
    ):
        self.add_box(
            slide,
            x,
            y,
            w,
            h,
            fill_color=self.theme.ide_bg,
            border_color=self.theme.ide_border,
            border_pt=max(1.0, self.theme.border_pt * 1.1),
        )
        hdr_h = 0.38
        self.add_box(
            slide,
            x + 0.02,
            y + 0.02,
            w - 0.04,
            hdr_h,
            fill_color=self.theme.ide_header,
            border_color=None,
            radius_in=max(0.0, self.theme.card_radius - 0.02),
        )

        for i, dot_hex in enumerate(("#FF5F56", "#FFBD2E", "#27C93F")):
            dot = slide.shapes.add_shape(
                MSO_SHAPE.OVAL,
                Inches(x + 0.16 + i * 0.20),
                Inches(y + 0.14),
                Inches(0.12),
                Inches(0.12),
            )
            dot.shadow.inherit = False
            dot.fill.solid()
            dot.fill.fore_color.rgb = rgb(dot_hex)
            dot.line.fill.background()

        self.add_text(
            slide,
            x + 0.82,
            y + 0.07,
            w - 1.0,
            0.26,
            filename,
            font_size=9.2,
            color=rgb("#94A3B8"),
            bold=True,
            font_name=self.theme.font_mono,
            valign=MSO_ANCHOR.MIDDLE,
        )

        tb = slide.shapes.add_textbox(
            Inches(x + 0.14),
            Inches(y + hdr_h + 0.10),
            Inches(w - 0.28),
            Inches(max(0.5, h - hdr_h - 0.20)),
        )
        tf = tb.text_frame
        tf.word_wrap = False
        tf.margin_left = Inches(0.04)
        tf.margin_top = Inches(0.02)

        hl_set = set(highlight_lines)
        lines = code.strip("\n").splitlines()
        token_re = re.compile(r'(".*?"|\'.*?\'|`.*?`|\b[A-Za-z_][A-Za-z0-9_]*\b|\s+|.)')

        for idx, raw_line in enumerate(lines, start=1):
            p = tf.paragraphs[0] if idx == 1 else tf.add_paragraph()
            p.space_before = Pt(0)
            p.space_after = Pt(2)

            is_hl = idx in hl_set
            r_num = p.add_run()
            marker = "▶" if is_hl else " "
            r_num.text = f"{marker}{idx:02d}  "
            r_num.font.name = self.theme.font_mono
            r_num.font.size = Pt(font_size)
            r_num.font.bold = is_hl
            r_num.font.color.rgb = self.theme.ide_highlight if is_hl else self.theme.ide_muted

            stripped = raw_line.lstrip()
            if stripped.startswith(("//", "#")):
                r_c = p.add_run()
                r_c.text = raw_line
                r_c.font.name = self.theme.font_mono
                r_c.font.size = Pt(font_size)
                r_c.font.color.rgb = self.theme.ide_comment
                continue

            for tok in token_re.findall(raw_line):
                r_t = p.add_run()
                r_t.text = tok
                r_t.font.name = self.theme.font_mono
                r_t.font.size = Pt(font_size)
                if tok.startswith(('"', "'", "`")):
                    r_t.font.color.rgb = self.theme.ide_string
                elif tok in CODE_KEYWORDS:
                    r_t.font.color.rgb = self.theme.ide_keyword
                    r_t.font.bold = True
                else:
                    r_t.font.color.rgb = self.theme.ide_text

        return tb

    def add_timeline(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        milestones: Sequence[dict],
    ) -> None:
        if not milestones:
            return

        n = len(milestones)
        gap = 0.18
        col_w = (w - gap * (n - 1)) / n
        rail_y = y + 0.34

        self.add_box(
            slide,
            x + col_w * 0.25,
            rail_y - 0.03,
            w - col_w * 0.50,
            0.06,
            fill_color=self.theme.border,
            border_color=None,
            radius_in=0.02,
        )

        palette = [self.theme.secondary, self.theme.accent, self.theme.warning, self.theme.purple]

        for i, ms in enumerate(milestones):
            cx = x + i * (col_w + gap)
            tone_c = self.tone_color(ms.get("tone")) if ms.get("tone") else palette[i % len(palette)]

            pill_w = min(col_w - 0.20, 1.85)
            self.add_pill(
                slide,
                cx + (col_w - pill_w) / 2,
                y + 0.12,
                pill_w,
                0.44,
                str(ms.get("date", f"FASE {i + 1}")),
                fill_color=tone_c,
                text_color=_contrast_text(tone_c),
                font_size=9.2,
                font_name=self.theme.font_mono,
            )

            card_y = y + 0.74
            card_h = max(1.5, h - 0.78)
            self.add_card(
                slide,
                cx,
                card_y,
                col_w,
                card_h,
                title=str(ms.get("title", "")),
                badge=str(ms.get("badge", "")),
                bullets=ms.get("bullets", []),
                accent_color=tone_c,
                bullet_font_size=10.5,
                title_font_size=13.2,
            )

    def add_image_panel(
        self,
        slide: Slide,
        x: float,
        y: float,
        w: float,
        h: float,
        image_path: str | Path,
        caption: str = "",
        accent_color: RGBColor | None = None,
    ) -> None:
        accent = accent_color or self.theme.accent
        self.add_box(
            slide,
            x,
            y,
            w,
            h,
            fill_color=self.theme.surface,
            border_color=self.theme.border,
        )

        cap_h = 0.36 if caption else 0.0
        pad = 0.16
        avail_w = w - 2 * pad
        avail_h = h - 2 * pad - cap_h

        img_file = Path(image_path)
        if img_file.is_file():
            with Image.open(img_file) as im:
                iw, ih = im.size
            ratio = iw / max(1, ih)
            box_ratio = avail_w / max(0.1, avail_h)
            if ratio >= box_ratio:
                draw_w = avail_w
                draw_h = avail_w / ratio
            else:
                draw_h = avail_h
                draw_w = avail_h * ratio

            ix = x + pad + (avail_w - draw_w) / 2
            iy = y + pad + (avail_h - draw_h) / 2
            slide.shapes.add_picture(
                str(img_file), Inches(ix), Inches(iy), Inches(draw_w), Inches(draw_h)
            )
        else:
            self.add_text(
                slide,
                x + pad,
                y + pad,
                avail_w,
                avail_h,
                f"[Imagen no encontrada: {img_file.name}]",
                font_size=11,
                color=self.theme.muted,
                font_name=self.theme.font_mono,
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )

        if caption:
            self.add_text(
                slide,
                x + pad,
                y + h - cap_h - 0.06,
                avail_w,
                cap_h,
                caption,
                font_size=9.8,
                color=accent,
                font_name=self.theme.font_sans,
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )

    # ------------------------------------------------------------------
    # PiP y Pie de página
    # ------------------------------------------------------------------

    def _draw_pip_frame(self, slide: Slide) -> None:
        pip_w = 2.55
        pip_h = 2.55
        pip_x = SLIDE_W_IN - MARGIN_X_IN - pip_w
        pip_y = 4.40
        self.add_box(
            slide,
            pip_x,
            pip_y,
            pip_w,
            pip_h,
            fill_color=self.theme.surface_alt,
            border_color=self.theme.accent,
            border_pt=max(1.1, self.theme.border_pt * 1.2),
        )
        self.add_text(
            slide,
            pip_x,
            pip_y + 0.10,
            pip_w,
            0.26,
            "LIVE CAM // PIP",
            font_size=8.5,
            color=self.theme.accent,
            bold=True,
            font_name=self.theme.font_mono,
            align=PP_ALIGN.CENTER,
        )

    def _finalize_footers(self) -> None:
        total = len(self._slides_meta)
        for idx, (slide, show_footer) in enumerate(self._slides_meta, start=1):
            if not show_footer:
                continue
            self.add_text(
                slide,
                MARGIN_X_IN,
                7.10,
                8.0,
                0.26,
                self.footer_label,
                font_size=8.5,
                color=self.theme.muted,
                font_name=self.theme.font_mono,
            )
            self.add_text(
                slide,
                SLIDE_W_IN - MARGIN_X_IN - 2.0,
                7.10,
                2.0,
                0.26,
                f"{idx:02d} / {total:02d}",
                font_size=8.5,
                color=self.theme.muted,
                font_name=self.theme.font_mono,
                align=PP_ALIGN.RIGHT,
            )

    def save(self, output_path: str | Path) -> Path:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        self._finalize_footers()
        self.prs.save(str(out))
        return out
