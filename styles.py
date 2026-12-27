DARK_COLORS: dict[str, str] = {
    "bg_main": "#090B0E",
    "bg_secondary": "#101318",
    "bg_panel": "#151A20",
    "border": "#292F38",
    "border_strong": "#3D4654",
    "text_primary": "#F0F2F4",
    "text_secondary": "#929BA6",
    "racing_red": "#E10600",
    "delta_positive": "#36B37E",
    "delta_negative": "#E05252",
    "telemetry_blue": "#4C9AFF",
    "telemetry_yellow": "#E5C453",
    "table_hover": "rgba(255, 255, 255, 0.03)",
    "input_bg": "#151A20",
}

LIGHT_COLORS: dict[str, str] = {
    "bg_main": "#FAFAFA",
    "bg_secondary": "#FFFFFF",
    "bg_panel": "#FFFFFF",
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "racing_red": "#D40500",
    "delta_positive": "#15803D",
    "delta_negative": "#B91C1C",
    "telemetry_blue": "#1D4ED8",
    "telemetry_yellow": "#B45309",
    "table_hover": "rgba(15, 23, 42, 0.04)",
    "input_bg": "#FFFFFF",
}

# Backward-compatible default token dict
COLORS = DARK_COLORS

DENSITY_OPTIONS = ["Balanced", "Compact", "Focused"]

DENSITY_TOKENS: dict[str, dict[str, str]] = {
    "Balanced": {
        "page_top_pad": "2.65rem",
        "block_gap": "0.85rem",
        "card_pad": "0.78rem 0.92rem",
        "kpi_size": "1.28rem",
        "table_pad_y": "0.44rem",
        "table_font": "0.80rem",
        "portrait_px": "52px",
        "chart_scale": "1.0",
    },
    "Compact": {
        "page_top_pad": "2.35rem",
        "block_gap": "0.52rem",
        "card_pad": "0.52rem 0.72rem",
        "kpi_size": "1.12rem",
        "table_pad_y": "0.28rem",
        "table_font": "0.75rem",
        "portrait_px": "42px",
        "chart_scale": "0.86",
    },
    "Focused": {
        "page_top_pad": "2.85rem",
        "block_gap": "1.05rem",
        "card_pad": "0.95rem 1.1rem",
        "kpi_size": "1.36rem",
        "table_pad_y": "0.48rem",
        "table_font": "0.82rem",
        "portrait_px": "58px",
        "chart_scale": "1.08",
    },
}


def get_palette(light_mode: bool = False) -> dict[str, str]:
    return LIGHT_COLORS if light_mode else DARK_COLORS

