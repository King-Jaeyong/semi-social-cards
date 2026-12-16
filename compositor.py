"""Freeform HTML scene compositor for generated art plus exact overlays."""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Literal

CANVAS_WIDTH, CANVAS_HEIGHT, SAFE = 1080, 1350, 80
ElementKind = Literal["illustration", "headline", "subtitle", "label", "metric", "callout", "annotation", "divider", "diagram", "takeaway", "brand", "svg_primitive"]

@dataclass(frozen=True)
class Region:
    x: float; y: float; width: float; height: float; z_index: int = 1
    def validate(self) -> None:
        if not all(0 <= value <= 1 for value in (self.x, self.y, self.width, self.height)) or self.width <= 0 or self.height <= 0 or self.x+self.width > 1 or self.y+self.height > 1:
            raise ValueError("FREEFORM_LAYOUT_SAFE: region must be normalized and in canvas")
        safe_x, safe_y = SAFE/CANVAS_WIDTH, SAFE/CANVAS_HEIGHT
        if self.x < safe_x or self.y < safe_y or self.x+self.width > 1-safe_x or self.y+self.height > 1-safe_y:
            raise ValueError("FREEFORM_LAYOUT_SAFE: region enters safe margin")
    def css(self) -> str: return f"left:{self.x*100:.4f}%;top:{self.y*100:.4f}%;width:{self.width*100:.4f}%;height:{self.height*100:.4f}%;z-index:{self.z_index}"

@dataclass(frozen=True)
class SceneElement:
    element_id: str; kind: ElementKind; region: Region; content: str = ""; asset_path: Path | None = None; evidence_refs: tuple[str, ...] = ()

def visual_occupancy(elements: list[SceneElement]) -> float:
    visual = [item.region.width * item.region.height for item in elements if item.kind in {"illustration", "diagram", "svg_primitive"}]
    return round(min(1.0, sum(visual)), 3)

def validate_scene(elements: list[SceneElement], *, technical: bool = True) -> list[str]:
    issues=[]
    for item in elements:
        try: item.region.validate()
        except ValueError: issues.append("FREEFORM_LAYOUT_SAFE")
        if item.kind == "illustration" and not item.asset_path: issues.append("MISSING_ASSET")
        if item.kind in {"headline", "subtitle", "label", "metric", "callout", "annotation", "takeaway"} and not item.content: issues.append("TEXT_OVERFLOW")
    occupancy=visual_occupancy(elements)
    if technical and not .40 <= occupancy <= .65: issues.append("VISUAL_OCCUPANCY")
    return sorted(set(issues))

def compose_card(elements: list[SceneElement], *, title: str = "Semiconductor card") -> str:
    issues=validate_scene(elements)
    if issues: raise ValueError(", ".join(issues))
    parts=[]
    for item in elements:
        style=item.region.css()
        if item.kind == "illustration":
            parts.append(f'<img class="scene illustration" alt="" src="{escape(item.asset_path.as_uri())}" style="{style}">')
        else:
            parts.append(f'<div class="scene {escape(item.kind)}" style="{style}">{escape(item.content)}</div>')
    return f'''<!doctype html><html><head><meta charset="utf-8"><title>{escape(title)}</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f4efe5;font-family:Arial,sans-serif}}.card{{width:1080px;height:1350px;position:relative;overflow:hidden;background:linear-gradient(135deg,#f8f1e6,#e5ebe6);color:#132832}}.scene{{position:absolute}}.illustration{{object-fit:cover;border-radius:18px}}.headline{{font-size:56px;font-weight:750;line-height:1.05}}.subtitle{{font-size:25px;line-height:1.35}}.label,.callout,.annotation{{font-size:20px;background:#fff9;padding:10px;border-radius:8px}}.metric{{font-size:42px;font-weight:bold}}.takeaway{{font-size:24px;border-left:4px solid #c97942;padding-left:14px}}
</style></head><body><article class="card">{''.join(parts)}</article></body></html>'''
