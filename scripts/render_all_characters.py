import os
import math
from PIL import Image, ImageEnhance, ImageDraw
import numpy as np

# Ensure target directories exist
CHAR_DIR = 'marlow/web/public/agentcraft/characters'
DIST_CHAR_DIR = 'marlow/web/dist/agentcraft/characters'
PORT_DIR = 'marlow/web/public/agentcraft/portraits'
DIST_PORT_DIR = 'marlow/web/dist/agentcraft/portraits'
os.makedirs(CHAR_DIR, exist_ok=True)
os.makedirs(DIST_CHAR_DIR, exist_ok=True)
os.makedirs(PORT_DIR, exist_ok=True)
os.makedirs(DIST_PORT_DIR, exist_ok=True)

# Core 6 characters extracted directly from official cast image
CORE_6 = {'marlow', 'juniper', 'kit', 'wren', 'rowan', 'tove'}

def render_isometric_character(skin_path: str, scale: int = 6) -> Image.Image:
    """Renders a 64x64 Minecraft skin into a 3D isometric standing character figure with vanilla shading."""
    skin = Image.open(skin_path).convert('RGBA')
    
    # Target canvas
    canvas_w = int(36 * scale)
    canvas_h = int(60 * scale)
    canvas = Image.new('RGBA', (canvas_w, canvas_h), (0, 0, 0, 0))
    
    # Isometric constants (30 degrees)
    cos30 = math.cos(math.radians(30))
    sin30 = math.sin(math.radians(30))
    
    def project_point(x, y, z, origin_x, origin_y):
        # x: right-left axis (+x goes right-down)
        # z: front-back depth axis (+z goes left-down)
        # y: vertical axis (+y goes down)
        screen_x = origin_x + (x * cos30 - z * cos30) * scale
        screen_y = origin_y + (y + (x * sin30 + z * sin30)) * scale
        return (int(screen_x), int(screen_y))

    def draw_box(min_pt, size, tex_top, tex_front, tex_right, origin):
        # min_pt = (x, y, z), size = (w, h, d)
        x0, y0, z0 = min_pt
        w, h, d = size
        
        # Draw visible faces for standard 3/4 view: Top, Front, Right (or Left)
        # 1. Top face (y = y0): (x, y0, z)
        # lighting: 1.05
        # 2. Front face (z = z0 + d): (x, y, z0 + d)
        # lighting: 0.88
        # 3. Right face (x = x0 + w): (x0 + w, y, z)
        # lighting: 0.70
        
        # To avoid pixel gaps, we render pixel by pixel
        # Front face
        for py in range(h):
            for px in range(w):
                c = tex_front.getpixel((px, py))
                if c[3] > 10:
                    lit_c = (int(c[0] * 0.92), int(c[1] * 0.92), int(c[2] * 0.92), c[3])
                    # 4 corners of unit voxel in front face
                    p1 = project_point(x0 + px, y0 + py, z0 + d, origin[0], origin[1])
                    p2 = project_point(x0 + px + 1, y0 + py, z0 + d, origin[0], origin[1])
                    p3 = project_point(x0 + px + 1, y0 + py + 1, z0 + d, origin[0], origin[1])
                    p4 = project_point(x0 + px, y0 + py + 1, z0 + d, origin[0], origin[1])
                    draw = ImageDraw.Draw(canvas)
                    draw.polygon([p1, p2, p3, p4], fill=lit_c)

        # Right face
        for py in range(h):
            for pz in range(d):
                c = tex_right.getpixel((pz, py))
                if c[3] > 10:
                    lit_c = (int(c[0] * 0.72), int(c[1] * 0.72), int(c[2] * 0.72), c[3])
                    p1 = project_point(x0 + w, y0 + py, z0 + pz, origin[0], origin[1])
                    p2 = project_point(x0 + w, y0 + py, z0 + pz + 1, origin[0], origin[1])
                    p3 = project_point(x0 + w, y0 + py + 1, z0 + pz + 1, origin[0], origin[1])
                    p4 = project_point(x0 + w, y0 + py + 1, z0 + pz, origin[0], origin[1])
                    draw = ImageDraw.Draw(canvas)
                    draw.polygon([p1, p2, p3, p4], fill=lit_c)

        # Top face
        for pz in range(d):
            for px in range(w):
                c = tex_top.getpixel((px, pz))
                if c[3] > 10:
                    lit_c = (min(255, int(c[0] * 1.05)), min(255, int(c[1] * 1.05)), min(255, int(c[2] * 1.05)), c[3])
                    p1 = project_point(x0 + px, y0, z0 + pz, origin[0], origin[1])
                    p2 = project_point(x0 + px + 1, y0, z0 + pz, origin[0], origin[1])
                    p3 = project_point(x0 + px + 1, y0, z0 + pz + 1, origin[0], origin[1])
                    p4 = project_point(x0 + px, y0, z0 + pz + 1, origin[0], origin[1])
                    draw = ImageDraw.Draw(canvas)
                    draw.polygon([p1, p2, p3, p4], fill=lit_c)

    origin = (canvas_w * 0.52, canvas_h * 0.08)
    
    # 1. Right Leg (x=-4..0, y=20..32, z=-2..2)
    r_leg_front = skin.crop((4, 20, 8, 32))
    r_leg_right = skin.crop((0, 20, 4, 32))
    r_leg_top = skin.crop((4, 16, 8, 20))
    draw_box((-4, 20, -2), (4, 12, 4), r_leg_top, r_leg_front, r_leg_right, origin)
    
    # 2. Left Leg (x=0..4, y=20..32, z=-2..2)
    l_leg_front = skin.crop((20, 52, 24, 64))
    l_leg_right = skin.crop((16, 52, 20, 64))
    l_leg_top = skin.crop((20, 48, 24, 52))
    draw_box((0, 20, -2), (4, 12, 4), l_leg_top, l_leg_front, l_leg_right, origin)
    
    # 3. Torso (x=-4..4, y=8..20, z=-2..2)
    torso_front = skin.crop((20, 20, 28, 32))
    torso_right = skin.crop((16, 20, 20, 32))
    torso_top = skin.crop((20, 16, 28, 20))
    draw_box((-4, 8, -2), (8, 12, 4), torso_top, torso_front, torso_right, origin)
    
    # 4. Right Arm (x=-8..-4, y=8..20, z=-2..2)
    r_arm_front = skin.crop((44, 20, 48, 32))
    r_arm_right = skin.crop((40, 20, 44, 32))
    r_arm_top = skin.crop((44, 16, 48, 20))
    draw_box((-8, 8, -2), (4, 12, 4), r_arm_top, r_arm_front, r_arm_right, origin)
    
    # 5. Left Arm (x=4..8, y=8..20, z=-2..2)
    l_arm_front = skin.crop((36, 52, 40, 64))
    l_arm_right = skin.crop((32, 52, 36, 64))
    l_arm_top = skin.crop((36, 48, 40, 52))
    draw_box((4, 8, -2), (4, 12, 4), l_arm_top, l_arm_front, l_arm_right, origin)
    
    # 6. Head (x=-4..4, y=0..8, z=-4..4)
    head_front = Image.alpha_composite(skin.crop((8, 8, 16, 16)), skin.crop((40, 8, 48, 16)))
    head_right = Image.alpha_composite(skin.crop((0, 8, 8, 16)), skin.crop((32, 8, 40, 16)))
    head_top = Image.alpha_composite(skin.crop((8, 0, 16, 8)), skin.crop((40, 0, 48, 8)))
    draw_box((-4, 0, -4), (8, 8, 8), head_top, head_front, head_right, origin)
    
    # Crop bounding box
    bbox = canvas.getbbox()
    if bbox:
        canvas = canvas.crop(bbox)
        
    return canvas

def generate_all():
    all_agents = [
        'marlow', 'tove', 'juniper', 'alder', 'kit', 'wren',
        'birch', 'fern', 'finch', 'rowan', 'clover', 'sable',
        'moss', 'reed', 'bramble', 'maple', 'ash', 'piper'
    ]
    
    for aid in all_agents:
        char_dest = f'{CHAR_DIR}/{aid}.png'
        dist_dest = f'{DIST_CHAR_DIR}/{aid}.png'
        
        # If it's one of core 6, we already have high res render extracted from the image
        if aid in CORE_6 and os.path.exists(char_dest):
            print(f'Preserving official high-res render for {aid}')
        else:
            skin_path = f'marlow/web/public/agentcraft/skins/{aid}.png'
            if os.path.exists(skin_path):
                img = render_isometric_character(skin_path, scale=7)
                img.save(char_dest)
                print(f'Generated isometric 3D render for {aid}: {img.size}')
        
        # Copy to dist
        if os.path.exists(char_dest):
            im = Image.open(char_dest)
            im.save(dist_dest)

if __name__ == '__main__':
    generate_all()
    print('All 18 character renders generated and copied to dist!')
