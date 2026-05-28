# main.py
import pygame
import sys
import math
import random
from engine import EcosystemManager

# === The "Image-Resembling" Theme Matrix ===
BG_COLOR = (14, 20, 28)       # Deep jungle-night shadow
GRID_COLOR = (18, 28, 46)
HUD_BG = (14, 18, 30)
HUD_BORDER = (74, 222, 128)
TEXT_GREEN = (74, 222, 128)   # Glowing green runic diagnostic text
LIGHT_SRC = (0.6, -0.9, 0.3)  # Dynamic high-overhead light (like the sun in the image)


def clamp_color(color):
    return tuple(max(0, min(255, int(c))) for c in color)


def create_background(width, height, is_night):
    top = (22, 42, 78) if not is_night else (8, 11, 22)
    bottom = (8, 14, 34) if not is_night else (3, 5, 12)
    background = pygame.Surface((width, height))
    bands = 64
    for row in range(bands):
        t = row / float(bands - 1)
        color = (
            int(top[0] * (1.0 - t) + bottom[0] * t),
            int(top[1] * (1.0 - t) + bottom[1] * t),
            int(top[2] * (1.0 - t) + bottom[2] * t),
        )
        pygame.draw.rect(background, color, (0, int(row * height / bands), width, math.ceil(height / bands)))

    for gx in range(0, width, 80):
        pygame.draw.line(background, GRID_COLOR, (gx, 0), (gx, height), 1)
    for gy in range(0, height, 80):
        pygame.draw.line(background, GRID_COLOR, (0, gy), (width, gy), 1)

    if is_night:
        for i in range(22):
            star_x = random.randint(16, width - 16)
            star_y = random.randint(16, height - 16)
            pygame.draw.circle(background, (220, 240, 255), (star_x, star_y), random.choice((1, 2)))

    return background


def calculate_3d_shade(base_color, normal_x, normal_y, normal_z, is_night):
    """Lambertian diffuse shader with extra specular calculation for a modern glossy look."""
    dot_product = (normal_x * LIGHT_SRC[0] + normal_y * LIGHT_SRC[1] + normal_z * LIGHT_SRC[2])
    ambient = 0.2 if is_night else 0.4
    
    specular = 0
    if dot_product > 0.8:
        specular = (dot_product - 0.8) * 120

    factor = max(ambient, min(1.0, (dot_product + 1.0) / 2.0))
    return (
        min(255, int(base_color[0] * factor + specular)), 
        min(255, int(base_color[1] * factor + specular)), 
        min(255, int(base_color[2] * factor + specular))
    )

def draw_shaded_3d_mesh_node(surface, cx, cy, rx, ry, base_color, angle_rad=0.0, is_night=False, steps=16):
    """Composites layered geometric data into a 'heavy, chiseled' 3D construct like the image."""
    if rx <= 0 or ry <= 0: return
    
    pad = int(max(rx, ry) * 3)
    seg_surf = pygame.Surface((pad * 2, pad * 2), pygame.SRCALPHA)
    scx, scy = pad, pad
    
    for i in range(steps):
        pct = (steps - i) / float(steps)
        curr_rx = int(rx * pct)
        curr_ry = int(ry * pct)
        
        nx = (i / float(steps)) * 0.4
        ny = -(i / float(steps)) * 0.4
        nz = math.sqrt(max(0.0, 1.0 - nx*nx - ny*ny))
        
        color = calculate_3d_shade(base_color, nx, ny, nz, is_night)
        lx = scx - int((1.0 - pct) * rx * 0.15)
        ly = scy + int((1.0 - pct) * ry * 0.15)
        
        pygame.draw.ellipse(seg_surf, color, (lx - curr_rx, ly - curr_ry, curr_rx * 2, curr_ry * 2))
    
    highlight_alpha = 180 if not is_night else 90
    pygame.draw.circle(seg_surf, (255, 255, 255, highlight_alpha), (scx - int(rx*0.25), scy - int(ry*0.25)), max(1, int(rx*0.12)))
    
    rot_surf = pygame.transform.rotate(seg_surf, -math.degrees(angle_rad))
    surface.blit(rot_surf, rot_surf.get_rect(center=(int(cx), int(cy))).topleft)

# ==================== ADVANCED CHISELED ANATOMY OVERRIDES ====================

def draw_snail_image_repro(screen, obj, size, color, angle, is_night):
    """T1 Snail: Layered heavy spiral shell spire and antenna."""
    bx = obj.x - math.cos(angle) * (size * 0.2)
    by = obj.y + math.sin(angle) * (size * 0.2)
    draw_shaded_3d_mesh_node(screen, bx, by, size * 1.1, size * 0.38, (245, 215, 185), angle, is_night)
    
    shell_color = clamp_color((int(color[0]*0.9), int(color[1]*1.1), int(color[2]*0.8)))
    sh_x = obj.x - math.cos(angle) * (size * 0.3)
    sh_y = obj.y - int(size * 0.2)
    
    draw_shaded_3d_mesh_node(screen, sh_x, sh_y, size * 0.8, size * 0.8, shell_color, angle, is_night)
    draw_shaded_3d_mesh_node(screen, sh_x - math.cos(angle)*int(size*0.1), sh_y, size * 0.5, size * 0.5, (255, 255, 255), angle + 0.6, is_night)
    
    hx = obj.x + math.cos(angle) * (size * 0.7)
    hy = obj.y - int(size * 0.1)
    draw_shaded_3d_mesh_node(screen, hx, hy, size * 0.35, size * 0.35, (235, 200, 170), angle, is_night)
    for ant_side in [-0.35, 0.35]:
        ax = hx + math.cos(angle + ant_side) * (size * 0.3)
        ay = hy + math.sin(angle + ant_side) * (size * 0.3)
        pygame.draw.line(screen, (200, 160, 130), (int(hx), int(hy)), (int(ax), int(ay)), 2)
        pygame.draw.circle(screen, color, (int(ax), int(ay)), 3)

def draw_t2_lizard(screen, obj, size, color, angle, is_night):
    """T2 Cyber Lizard: Low profile flat body core with scuttling limbs."""
    draw_shaded_3d_mesh_node(screen, obj.x, obj.y, size * 0.95, size * 0.48, color, angle, is_night)
    leg_cycle = math.sin(obj.anim_tick * 0.25) * (size * 0.25)
    for side in [-1, 1]: 
        for fb in [-0.45, 0.4]: 
            lx = obj.x + math.cos(angle + fb) * (size * 0.6) + math.cos(angle + math.pi/2 * side) * (size * 0.5)
            ly = obj.y + math.sin(angle + fb) * (size * 0.6) + math.sin(angle + math.pi/2 * side) * (size * 0.5) + leg_cycle
            pygame.draw.line(screen, color, (int(obj.x), int(obj.y)), (int(lx), int(ly)), 3)
            pygame.draw.circle(screen, (34, 211, 238), (int(lx), int(ly)), 4)

    hx = obj.x + math.cos(angle) * (size * 0.82)
    hy = obj.y + math.sin(angle) * (size * 0.1)
    draw_shaded_3d_mesh_node(screen, hx, hy, size * 0.38, size * 0.32, color, angle, is_night)
    tx, ty = obj.x, obj.y
    for i in range(4):
        tx -= math.cos(angle) * (size * 0.28)
        ty -= math.sin(angle) * (size * 0.28)
        pygame.draw.circle(screen, (255, 0, 120), (int(tx), int(ty)), max(2, int(5 - i)))

def draw_t3_croc(screen, obj, size, color, angle, is_night):
    """T3 Armored Croc: Flattened wide body segment armor with ridge scales."""
    segments = obj.dna.traits.get("body_segments", 5)
    for i in range(segments - 1, -1, -1):
        h_pos = max(0, len(obj.history) - 1 - (i * 3))
        px, py = obj.history[h_pos]
        factor = math.sin((1.0 - (i / float(segments))) * math.pi * 0.8)
        rad_x = max(6, int(size * 0.82 * factor))
        rad_y = max(4, int(size * 0.45 * factor))
        draw_shaded_3d_mesh_node(screen, px, py, rad_x, rad_y, color, angle, is_night)
        if i > 0 and i % 2 == 0:
            pygame.draw.circle(screen, (0, 255, 180), (int(px), int(py - rad_y)), 3)

    hx = obj.x + math.cos(angle) * (size * 0.7)
    hy = obj.y
    draw_shaded_3d_mesh_node(screen, hx, hy, size * 0.5, size * 0.35, color, angle, is_night)
    draw_shaded_3d_mesh_node(screen, hx + math.cos(angle)*4, hy + 4, size * 0.45, size * 0.2, (245, 250, 255), angle, is_night)

def draw_raptor_image_repro(screen, obj, size, color, angle, is_night):
    """T5 Raptor: Upright runner architecture with isolated long tail geometry."""
    cx, cy = obj.x, obj.y - int(size * 0.4)
    draw_shaded_3d_mesh_node(screen, cx, cy, size * 0.65, size * 0.65, color, angle + 0.2, is_night)
    hip_x = obj.x - math.cos(angle) * (size * 0.4)
    hip_y = obj.y - int(size * 0.2)
    draw_shaded_3d_mesh_node(screen, hip_x, hip_y, size * 0.48, size * 0.48, color, angle, is_night)
    
    hx = cx + math.cos(angle) * (size * 0.7)
    hy = cy - int(size * 0.4)
    draw_shaded_3d_mesh_node(screen, hx, hy, size * 0.4, size * 0.3, color, angle, is_night)
    
    ax = cx + math.cos(angle) * (size * 0.4)
    ay = cy + int(size * 0.1)
    pygame.draw.line(screen, (250, 250, 255), (int(cx), int(cy)), (int(ax), int(ay)), 3)

    tx, ty = hip_x, hip_y
    for i in range(5):
        tx -= math.cos(angle - 0.1) * (size * 0.35)
        ty -= math.sin(angle - 0.1) * (size * 0.1)
        pygame.draw.circle(screen, color, (int(tx), int(ty)), max(3, int(size * 0.25 * (1 - i/5.0))))

def draw_trex_image_repro(screen, obj, size, color, angle, is_night):
    """T8 Apex MechaRex: Bulk shoulder block, massive bone jaw skull, tiny forward arms."""
    cx, cy = obj.x, obj.y - int(size * 0.5)
    draw_shaded_3d_mesh_node(screen, cx, cy, size * 0.9, size * 0.8, color, angle, is_night)
    hx = cx + math.cos(angle) * (size * 0.7)
    hy = cy - int(size * 0.25)
    draw_shaded_3d_mesh_node(screen, hx, hy, size * 0.65, size * 0.55, color, angle, is_night)
    
    ex = hx + math.cos(angle + 0.3) * (size * 0.3)
    ey = hy + math.sin(angle + 0.3) * (size * 0.3)
    e_color = (255, 0, 50) if not is_night else (255, 250, 0)
    pygame.draw.circle(screen, e_color, (int(ex), int(ey)), 4)
    
    ax = cx + math.cos(angle + 0.4) * (size * 0.35)
    ay = cy + int(size * 0.2)
    pygame.draw.line(screen, (245, 250, 255), (int(cx), int(cy)), (int(ax), int(ay)), 3)

    tx, ty = cx - math.cos(angle) * (size * 0.6), cy + int(size * 0.2)
    for i in range(4):
        tx -= math.cos(angle) * (size * 0.4)
        ty += math.sin(angle) * (size * 0.1)
        draw_shaded_3d_mesh_node(screen, tx, ty, int(size * 0.45 * (1 - i/4.0)), int(size * 0.45 * (1 - i/4.0)), color, angle, is_night)

def draw_t13_glider(screen, obj, size, color, angle, is_night):
    """T13 Glider: Airframe delta body wings soaring high above land shadows."""
    alt_y = obj.y - 55
    pygame.draw.ellipse(screen, (11, 15, 24), (int(obj.x - size*0.6), int(obj.y - size*0.3), int(size*1.2), int(size*0.6)))
    for side in [-1, 1]:
        w_angle = angle + (math.pi * 0.75 * side)
        tip_x = obj.x + math.cos(w_angle) * (size * 1.5)
        tip_y = alt_y + math.sin(w_angle) * (size * 1.5)
        pygame.draw.line(screen, (255, 255, 255), (int(obj.x), int(alt_y)), (int(tip_x), int(tip_y)), 5)
    draw_shaded_3d_mesh_node(screen, obj.x, alt_y, size * 0.8, size * 0.45, color, angle, is_night)

def draw_t21_phoenix(screen, obj, size, color, angle, is_night):
    """T21 Sky Monarch: Oscillating wing arrays with long trailing tail lines."""
    alt_y = obj.y - 65
    pygame.draw.ellipse(screen, (10, 14, 22), (int(obj.x - size*0.7), int(obj.y - size*0.35), int(size*1.4), int(size*0.7)))
    wing_flap = math.sin(obj.anim_tick * 2.5) * (size * 0.8)
    for side in [-1, 1]:
        w_angle = angle + (math.pi/2 * side)
        tip_x = obj.x + math.cos(w_angle) * (size * 1.6)
        tip_y = alt_y + math.sin(w_angle) * (size * 1.2) + (wing_flap * side)
        pygame.draw.line(screen, color, (int(obj.x), int(alt_y)), (int(tip_x), int(tip_y)), 5)
    draw_shaded_3d_mesh_node(screen, obj.x, alt_y, size * 0.85, size * 0.45, color, angle, is_night)

def draw_t34_behemoth(screen, obj, size, color, angle, is_night):
    """T34 Behemoth: Massive endgame heavy titan carrying crystal node batteries."""
    segments = obj.dna.traits.get("body_segments", 8)
    for i in range(segments - 1, -1, -1):
        h_pos = max(0, len(obj.history) - 1 - (i * 4))
        px, py = obj.history[h_pos]
        factor = math.sin((1.0 - (i / float(segments))) * math.pi)
        rad_x = max(8, int(size * (0.55 + 0.9 * factor)))
        rad_y = max(8, int(size * (0.55 + 0.75 * factor)))
        z_level = -int(size * 0.3 * factor)
        draw_shaded_3d_mesh_node(screen, px, py + z_level, rad_x, rad_y, color, angle, is_night)
        if i > 1 and i < segments - 2 and i % 2 == 0:
            draw_shaded_3d_mesh_node(screen, px, py + z_level - rad_y, size * 0.2, size * 0.45, (255, 0, 110), angle + math.pi/2, is_night)

ANIMAL_DRAW_MAP = {
    "snail_spiral": draw_snail_image_repro,
    "cyber_lizard": draw_t2_lizard,
    "armored_croc": draw_t3_croc,
    "plasma_raptor": draw_raptor_image_repro,
    "apex_trex": draw_trex_image_repro,
    "sky_glider": draw_t13_glider,
    "phoenix_drone": draw_t21_phoenix,
    "cosmic_behemoth": draw_t34_behemoth,
}

# ==================== ENVIRONMENT PIPELINE MANAGEMENT ====================

def draw_heavy_mesh_column_citadel(surface, x, y, radius, height, core_color, is_night, b_tier):
    """Differentiates background styles: low tiers make ancient masonry ruins, high tiers build domes."""
    if b_tier <= 3:
        core_color = (155, 158, 162)
    
    pygame.draw.ellipse(surface, (5, 8, 14), (x - radius, y - 6, radius * 2, 12))
    steps = 10
    for i in range(steps):
        pct = i / float(steps)
        edge_x = int(-radius + (pct * radius * 2))
        nx = edge_x / float(radius)
        color = calculate_3d_shade(core_color, nx, -0.2, math.sqrt(max(0.0, 1.0 - nx*nx)), is_night)
        pygame.draw.rect(surface, color, (x + edge_x, y - height, int(radius*2/steps)+1, height))
        
        if b_tier >= 8:
            for ring_h in [int(height * 0.25), int(height * 0.6), int(height * 0.9)]:
                pygame.draw.ellipse(surface, (255, 255, 255), (x - radius - 2, y - ring_h, radius * 2 + 4, 4), 1)
                
    draw_shaded_3d_mesh_node(surface, x, y - height - 5, radius * 0.9, radius * 0.9, core_color, is_night=is_night, steps=12)

def initialize_game():
    pygame.init()
    WIDTH, HEIGHT = 1200, 800
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Procedural Bio-Sandbox (MESH Image Replica)")
    
    clock = pygame.time.Clock()
    manager = EcosystemManager(WIDTH, HEIGHT)
    font_hud = pygame.font.SysFont("Segoe UI", 13, bold=True)
    
    day_background = create_background(WIDTH, HEIGHT, False)
    night_background = create_background(WIDTH, HEIGHT, True)

    while True:
        background = night_background if manager.is_night else day_background
        screen.blit(background, (0, 0))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if event.button == 1:
                    manager.spawn_baseline(mx, my)
                elif event.button == 3:
                    from dna import AnimalDNA
                    from engine import InstanceAnimal
                    cheat_tier = random.choice([1, 2, 3, 5, 8, 13, 21, 34])
                    manager.active_population.append(InstanceAnimal(mx, my, AnimalDNA(tier=cheat_tier)))
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_n:
                    manager.is_night = not manager.is_night
                elif event.key == pygame.K_c:
                    manager.active_population.clear()

        manager.process_frame_updates(None, False)

        for plant in manager.flora:
            draw_shaded_3d_mesh_node(screen, plant.x, plant.y, plant.radius + 3, plant.radius + 3, (0, 245, 140), steps=12)

        render_queue = []
        for b in manager.bases:
            render_queue.append(("citadel", b.y, b))
            for struct in b.outposts:
                render_queue.append(("building", struct.y, struct))
        for animal in manager.active_population:
            render_queue.append(("animal", animal.y, animal))

        render_queue.sort(key=lambda item: item[1])

        for item_type, _, obj in render_queue:
            if item_type == "citadel":
                draw_heavy_mesh_column_citadel(screen, obj.x, obj.y, obj.radius, 55, obj.color, manager.is_night, obj.tier)
            elif item_type == "building":
                t_color = (0, 160, 255) if obj.b_type == "tower" else (245, 0, 160)
                draw_heavy_mesh_column_citadel(screen, obj.x, obj.y, obj.radius, obj.height, t_color, manager.is_night, 1)
            elif item_type == "animal":
                size = obj.dna.traits["size"]
                color = obj.dna.traits["color_profile"]
                angle = math.atan2(obj.vy, obj.vx)

                draw_fn = ANIMAL_DRAW_MAP.get(obj.dna.anatomy, draw_t2_lizard)
                draw_fn(screen, obj, size, color, angle, manager.is_night)

                energy_ratio = max(0.0, min(1.0, obj.energy / 120.0))
                health_bar_width = max(28, int(size * 1.6))
                bar_x = int(obj.x - health_bar_width * 0.5)
                bar_y = int(obj.y - size - 24)
                pygame.draw.rect(screen, (20, 24, 32), (bar_x, bar_y, health_bar_width, 6), border_radius=3)
                pygame.draw.rect(screen, (255, 190, 50), (bar_x, bar_y, int(health_bar_width * energy_ratio), 6), border_radius=3)

                name_lbl = font_hud.render(f"{obj.dna.name} [T{obj.dna.tier}]", True, (255, 255, 255))
                y_offset = 85 if obj.dna.diet_type == "avian" else 35
                screen.blit(name_lbl, (obj.x - name_lbl.get_width() // 2, obj.y - size - y_offset))

        pygame.draw.rect(screen, HUD_BG, (30, 30, 420, 88), border_radius=10)
        pygame.draw.rect(screen, HUD_BORDER, (30, 30, 420, 88), width=2, border_radius=10)
        screen.blit(font_hud.render(f"🎮 BIO-NET ENGINE OVERWATCH:", True, TEXT_GREEN), (45, 38))
        screen.blit(font_hud.render(f"TOTAL ACTIVE UNITS: {len(manager.active_population)}", True, (200, 220, 240)), (45, 58))
        screen.blit(font_hud.render(f"N: toggle night / C: clear critters", True, (180, 210, 255)), (45, 78))

        mode_text = "NIGHT MODE" if manager.is_night else "DAY MODE"
        screen.blit(font_hud.render(mode_text, True, (255, 185, 60)), (360, 58))

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    initialize_game()