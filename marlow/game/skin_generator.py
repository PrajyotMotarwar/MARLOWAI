"""Generates distinct 64x64 Minecraft-compatible pixel art skins for all 18 Marlow AI agents."""

from pathlib import Path
from typing import Dict, Tuple
from PIL import Image, ImageDraw


# Distinct color palettes for all 18 agents
AGENT_PALETTES: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    # 1. Marlow (Executive Lead)
    "marlow": {
        "hair": (200, 205, 215),  # Silver
        "skin": (228, 194, 168),
        "clothes_main": (61, 69, 128),  # Deep Indigo chore coat
        "clothes_accent": (233, 229, 222),  # Cream shirt
        "pants": (50, 52, 60),  # Graphite trousers
        "badge": (214, 159, 61),  # Brass executive badge
    },
    # 2. Tove (Executive Supervisor)
    "tove": {
        "hair": (70, 75, 95),  # Slate navy hair
        "skin": (235, 205, 185),
        "clothes_main": (85, 105, 145),  # Slate-blue blazer
        "clothes_accent": (240, 240, 245),  # Silver blouse
        "pants": (45, 50, 65),
        "badge": (190, 200, 220),  # Silver supervisor badge
    },
    # 3. Juniper (Lead Researcher)
    "juniper": {
        "hair": (40, 35, 30),  # Espresso coils
        "skin": (195, 145, 115),
        "clothes_main": (142, 102, 191),  # Violet cardigan
        "clothes_accent": (244, 239, 230),  # Cream turtleneck
        "pants": (45, 42, 55),
        "badge": (214, 159, 61),  # Brass research badge
    },
    # 4. Alder (Lead Architect)
    "alder": {
        "hair": (80, 65, 55),  # Chestnut brown
        "skin": (225, 190, 165),
        "clothes_main": (46, 85, 60),  # Forest green jacket
        "clothes_accent": (215, 225, 210),  # Sage shirt
        "pants": (40, 48, 42),
        "badge": (180, 140, 70),  # Bronze architect ruler pin
    },
    # 5. Kit (Backend Engineer)
    "kit": {
        "hair": (215, 105, 50),  # Ginger hair
        "skin": (238, 202, 175),
        "clothes_main": (60, 116, 179),  # Cobalt hoodie
        "clothes_accent": (244, 239, 230),  # Cream drawstrings & headphones
        "pants": (80, 65, 50),  # Walnut cargos
        "badge": (214, 159, 61),  # Builder badge
    },
    # 6. Wren (Frontend Engineer)
    "wren": {
        "hair": (220, 185, 110),  # Honey blonde
        "skin": (235, 200, 175),
        "clothes_main": (90, 165, 205),  # Ice-blue fleece
        "clothes_accent": (240, 248, 255),
        "pants": (55, 65, 80),
        "badge": (56, 189, 248),  # Sky blue frontend badge
    },
    # 7. Birch (Database Engineer)
    "birch": {
        "hair": (60, 50, 45),  # Dark earth brown
        "skin": (220, 185, 160),
        "clothes_main": (180, 115, 50),  # Earth-amber canvas shirt
        "clothes_accent": (245, 235, 215),
        "pants": (65, 50, 40),
        "badge": (245, 158, 11),  # Amber database badge
    },
    # 8. Fern (UI/UX Designer)
    "fern": {
        "hair": (160, 120, 90),  # Caramel wavy hair
        "skin": (230, 195, 170),
        "clothes_main": (95, 145, 110),  # Sage-green designer tunic
        "clothes_accent": (235, 245, 235),
        "pants": (50, 65, 55),
        "badge": (16, 185, 129),  # Emerald design stylus badge
    },
    # 9. Finch (QA Testing Engineer)
    "finch": {
        "hair": (50, 50, 60),  # Short graphite
        "skin": (225, 190, 165),
        "clothes_main": (195, 60, 60),  # Crimson QA vest
        "clothes_accent": (245, 245, 245),  # White undershirt
        "pants": (45, 45, 50),
        "badge": (239, 68, 68),  # Crimson test pass badge
    },
    # 10. Rowan (Code Reviewer)
    "rowan": {
        "hair": (110, 85, 120),  # Dusty violet-tinted grey
        "skin": (225, 195, 175),
        "clothes_main": (120, 60, 105),  # Mulberry coat
        "clothes_accent": (240, 230, 240),
        "pants": (50, 45, 55),
        "badge": (168, 85, 247),  # Review badge
    },
    # 11. Clover (Debugging & Repair)
    "clover": {
        "hair": (40, 40, 45),  # Black bob
        "skin": (230, 195, 170),
        "clothes_main": (50, 130, 75),  # Emerald tech apron
        "clothes_accent": (225, 240, 230),
        "pants": (45, 55, 48),
        "badge": (34, 197, 94),  # Bug repair badge
    },
    # 12. Sable (Security Analyst)
    "sable": {
        "hair": (25, 25, 30),  # Jet black slicked
        "skin": (215, 185, 165),
        "clothes_main": (30, 32, 38),  # Matte-black tactical coat
        "clothes_accent": (70, 75, 85),  # Graphite trim
        "pants": (25, 25, 30),
        "badge": (239, 68, 68),  # Glowing red cyber shield badge
    },
    # 13. Moss (DevOps Engineer)
    "moss": {
        "hair": (85, 75, 60),  # Military crewcut
        "skin": (220, 185, 160),
        "clothes_main": (90, 105, 70),  # Olive-drab utility jumpsuit
        "clothes_accent": (140, 120, 80),  # Toolbelt tan
        "pants": (75, 88, 60),
        "badge": (234, 179, 8),  # Cloud gear badge
    },
    # 14. Reed (API Integration)
    "reed": {
        "hair": (95, 80, 70),  # Parted brown
        "skin": (230, 195, 170),
        "clothes_main": (40, 120, 130),  # Deep teal sweater
        "clothes_accent": (230, 245, 245),
        "pants": (45, 55, 60),
        "badge": (20, 184, 166),  # API webhooks badge
    },
    # 15. Bramble (AI/ML Engineer)
    "bramble": {
        "hair": (55, 45, 70),  # Indigo-black
        "skin": (225, 190, 165),
        "clothes_main": (95, 55, 135),  # Dark amethyst tech coat
        "clothes_accent": (56, 189, 248),  # Cyan optic trim
        "pants": (40, 35, 50),
        "badge": (139, 92, 246),  # Neural node badge
    },
    # 16. Maple (Data Engineer)
    "maple": {
        "hair": (160, 90, 60),  # Auburn red hair
        "skin": (235, 200, 175),
        "clothes_main": (185, 95, 55),  # Warm copper utility jacket
        "clothes_accent": (245, 230, 215),
        "pants": (60, 50, 45),
        "badge": (249, 115, 22),  # Data pipeline badge
    },
    # 17. Ash (Performance Analyst)
    "ash": {
        "hair": (180, 185, 195),  # Ash-platinum hair
        "skin": (230, 195, 175),
        "clothes_main": (115, 125, 135),  # Steel-grey lab coat
        "clothes_accent": (245, 245, 250),
        "pants": (55, 60, 68),
        "badge": (14, 165, 233),  # Latency stopwatch badge
    },
    # 18. Piper (Technical Writer)
    "piper": {
        "hair": (110, 80, 60),  # Soft chestnut hair in bun
        "skin": (235, 205, 180),
        "clothes_main": (215, 195, 160),  # Vintage parchment cardigan
        "clothes_accent": (75, 65, 60),  # Walnut collar & inkwell pin
        "pants": (65, 55, 50),
        "badge": (168, 162, 158),  # Quill & ink badge
    },
}


def generate_agent_skin(agent_id: str, output_path: Path) -> Path:
    """Generates a complete 64x64 Minecraft-compatible skin PNG for an agent."""
    pal = AGENT_PALETTES.get(agent_id.lower(), AGENT_PALETTES["marlow"])

    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    skin_col = pal["skin"]
    hair_col = pal["hair"]
    main_col = pal["clothes_main"]
    acc_col = pal["clothes_accent"]
    pants_col = pal["pants"]
    badge_col = pal["badge"]

    # 1. Head (0, 0) to (32, 16)
    # Base skin on all head sides
    draw.rectangle([0, 0, 31, 15], fill=skin_col)
    # Hair on top, back, sides
    draw.rectangle([8, 0, 15, 7], fill=hair_col)  # Top
    draw.rectangle([24, 8, 31, 15], fill=hair_col)  # Back
    draw.rectangle([0, 8, 7, 11], fill=hair_col)  # Right side upper
    draw.rectangle([16, 8, 23, 11], fill=hair_col)  # Left side upper
    # Hairline on front
    draw.rectangle([8, 8, 15, 9], fill=hair_col)
    # Eyes on front face: x=9,10 and x=13,14 at y=12
    draw.point((9, 12), fill=(255, 255, 255))
    draw.point((10, 12), fill=(50, 70, 100))  # Pupil
    draw.point((13, 12), fill=(50, 70, 100))  # Pupil
    draw.point((14, 12), fill=(255, 255, 255))
    # Mouth
    draw.point((11, 14), fill=(190, 120, 105))
    draw.point((12, 14), fill=(190, 120, 105))

    # 2. Torso (16, 16) to (40, 32)
    # Main garment
    draw.rectangle([16, 16, 39, 31], fill=main_col)
    # Collar / inner shirt accent on front torso (20-27, 20-23)
    draw.rectangle([22, 20, 25, 23], fill=acc_col)
    # Department Badge on chest (left breast: x=25, 26, y=22, 23)
    draw.rectangle([25, 22, 26, 23], fill=badge_col)
    # Belt / lower waist trim
    draw.rectangle([20, 30, 27, 31], fill=(40, 35, 30))

    # 3. Right Arm (40, 16) to (55, 31)
    draw.rectangle([40, 16, 55, 31], fill=main_col)
    # Hands (cuffs/skin at bottom)
    draw.rectangle([44, 28, 47, 31], fill=skin_col)

    # 4. Left Arm (32, 48) to (47, 63)
    draw.rectangle([32, 48, 47, 63], fill=main_col)
    draw.rectangle([36, 60, 39, 63], fill=skin_col)

    # 5. Right Leg (0, 16) to (15, 31)
    draw.rectangle([0, 16, 15, 31], fill=pants_col)
    # Shoes at bottom
    draw.rectangle([4, 28, 7, 31], fill=(45, 35, 30))

    # 6. Left Leg (16, 48) to (31, 63)
    draw.rectangle([16, 48, 31, 63], fill=pants_col)
    # Shoes at bottom
    draw.rectangle([20, 60, 23, 63], fill=(45, 35, 30))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(output_path), "PNG")
    return output_path


def generate_all_skins(output_dir: Path) -> Dict[str, Path]:
    """Generates skins for all 18 agents."""
    results = {}
    for agent_id in AGENT_PALETTES.keys():
        dest = output_dir / f"{agent_id}.png"
        generate_agent_skin(agent_id, dest)
        results[agent_id] = dest
    return results


if __name__ == "__main__":
    out = Path(__file__).parent / "assets" / "textures" / "entity" / "agent"
    generate_all_skins(out)
    print(f"Generated 18 agent skins in {out}")
