"""Programmatic multi-resolution Windows .ico generator for Resume & Keyword ATS Matcher.

Generates a crisp Royal Plum-Slate (#1E1B2E), Vibrant Teal (#14B8A6), and Coral Rose (#F43F5E)
document-target bullseye badge icon across 16x16, 32x32, 48x48, and 256x256 resolutions.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw


BG_PLUM = "#1E1B2E"
PANEL_SLATE = "#2A2640"
BORDER_SLATE = "#3F3A5E"
ACCENT_TEAL = "#14B8A6"
ACCENT_CORAL = "#F43F5E"
ACCENT_EMERALD = "#10B981"
TEXT_LIGHT = "#F8FAFC"
TEXT_MUTED = "#CBD5E1"


def render_icon_frame(size: int) -> Image.Image:
    """Render a crisp anti-aliased icon frame by supersampling at 4x."""
    scale = 4
    s = size * scale
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Outer rounded badge in Royal Plum-Slate with subtle border
    pad = int(s * 0.04)
    radius = int(s * 0.22)
    draw.rounded_rectangle(
        [pad, pad, s - pad, s - pad],
        radius=radius,
        fill=BG_PLUM,
        outline=BORDER_SLATE,
        width=max(2, int(s * 0.025)),
    )

    # Document sheet silhouette on left-center
    doc_left = int(s * 0.16)
    doc_top = int(s * 0.15)
    doc_right = int(s * 0.68)
    doc_bottom = int(s * 0.85)
    doc_radius = int(s * 0.07)
    draw.rounded_rectangle(
        [doc_left, doc_top, doc_right, doc_bottom],
        radius=doc_radius,
        fill=PANEL_SLATE,
        outline=ACCENT_TEAL,
        width=max(2, int(s * 0.028)),
    )

    # Header bar on document
    bar_x0 = int(s * 0.23)
    bar_x1 = int(s * 0.56)
    bar_h = max(2, int(s * 0.045))
    draw.rounded_rectangle(
        [bar_x0, int(s * 0.25), bar_x1, int(s * 0.25) + bar_h],
        radius=bar_h // 2,
        fill=ACCENT_TEAL,
    )

    # Resume lines
    line_specs = [
        (0.36, 0.58, TEXT_LIGHT),
        (0.47, 0.50, TEXT_MUTED),
        (0.58, 0.44, TEXT_MUTED),
        (0.69, 0.48, ACCENT_EMERALD),
    ]
    line_h = max(2, int(s * 0.032))
    for y_frac, x1_frac, color in line_specs:
        y0 = int(s * y_frac)
        draw.rounded_rectangle(
            [bar_x0, y0, int(s * x1_frac), y0 + line_h],
            radius=line_h // 2,
            fill=color,
        )

    # Target bullseye badge overlapping lower-right of document
    cx = int(s * 0.69)
    cy = int(s * 0.67)
    outer_r = int(s * 0.23)
    mid_r = int(s * 0.15)
    inner_r = int(s * 0.075)

    # Dark halo behind bullseye for crisp contrast
    halo_r = int(s * 0.26)
    draw.ellipse(
        [cx - halo_r, cy - halo_r, cx + halo_r, cy + halo_r],
        fill=BG_PLUM,
    )
    # Outer Teal ring
    draw.ellipse(
        [cx - outer_r, cy - outer_r, cx + outer_r, cy + outer_r],
        fill=ACCENT_TEAL,
    )
    # Middle Plum cutout ring
    draw.ellipse(
        [cx - mid_r, cy - mid_r, cx + mid_r, cy + mid_r],
        fill=BG_PLUM,
    )
    # Inner Coral bullseye center
    draw.ellipse(
        [cx - inner_r, cy - inner_r, cx + inner_r, cy + inner_r],
        fill=ACCENT_CORAL,
    )

    return img.resize((size, size), Image.Resampling.LANCZOS)


def generate_icon(output_path: Path) -> Path:
    """Generate multi-resolution .ico file at output_path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sizes = [16, 32, 48, 256]
    # Render base at 256 and pass explicit sizes for ICO writer
    base_img = render_icon_frame(256)
    frames = [render_icon_frame(sz) for sz in sizes[:-1]]
    base_img.save(
        output_path,
        format="ICO",
        sizes=[(sz, sz) for sz in sizes],
        append_images=frames,
    )
    return output_path


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    ico_path = project_root / "assets" / "app_icon.ico"
    generate_icon(ico_path)
    print(f"Generated icon: {ico_path} ({ico_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
