from __future__ import annotations

from typing import Any, Dict, List, Optional


class ThemeEngine:
    DEFAULT_LIGHT = {
        "background": "#FFFFFF",
        "foreground": "#1E3A8A",
        "accent": ["#0B69AF", "#2563EB", "#10B981", "#F59E0B", "#EF4444"],
        "surface": "#F3F4F6",
        "border": "#D1D5DB",
        "text": "#111827",
    }

    DEFAULT_DARK = {
        "background": "#0F172A",
        "foreground": "#F8FAFC",
        "accent": ["#38BDF8", "#60A5FA", "#22C55E", "#FBBF24", "#F97316"],
        "surface": "#1E293B",
        "border": "#334155",
        "text": "#E2E8F0",
    }

    ENTERPRISE_PALETTES = {
        "blue": ["#0B69AF", "#1D4ED8", "#2563EB", "#3B82F6", "#60A5FA"],
        "emerald": ["#047857", "#10B981", "#34D399", "#6EE7B7", "#A7F3D0"],
        "sunset": ["#C2410C", "#EA580C", "#F59E0B", "#FDE047", "#FEE2E2"],
    }

    def generate(
        self,
        theme_mode: str = "light",
        branding: Optional[Dict[str, Any]] = None,
        measures: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        palette = self._build_palette(theme_mode, branding)
        accent_map = self._build_accent_map(measures or [], palette["accent"])
        return {
            "theme_name": branding.get("theme_name", "Enterprise Analytics") if branding else "Enterprise Analytics",
            "theme_mode": theme_mode,
            "branding": branding or {},
            "colors": palette,
            "font_family": branding.get("font_family", "Inter, Segoe UI, sans-serif") if branding else "Inter, Segoe UI, sans-serif",
            "visual_color_map": accent_map,
            "background_color": palette["background"],
            "surface_color": palette["surface"],
            "text_color": palette["text"],
            "border_color": palette["border"],
        }

    def _build_palette(self, theme_mode: str, branding: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        if branding and branding.get("primary_color"):
            accent = [branding["primary_color"]] + branding.get("accent_colors", self.DEFAULT_LIGHT["accent"][:4])
            return {
                "background": branding.get("background_color", self.DEFAULT_LIGHT["background"]),
                "foreground": branding.get("foreground_color", self.DEFAULT_LIGHT["foreground"]),
                "accent": accent,
                "surface": branding.get("surface_color", self.DEFAULT_LIGHT["surface"]),
                "border": branding.get("border_color", self.DEFAULT_LIGHT["border"]),
                "text": branding.get("text_color", self.DEFAULT_LIGHT["text"]),
            }

        return self.DEFAULT_LIGHT if theme_mode == "light" else self.DEFAULT_DARK

    def _build_accent_map(self, measures: List[str], accent_palette: List[str]) -> Dict[str, str]:
        mapping = {}
        for index, measure in enumerate(measures):
            mapping[measure] = accent_palette[index % len(accent_palette)]
        return mapping
