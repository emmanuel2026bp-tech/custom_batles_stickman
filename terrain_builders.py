import math
import os
import random
from typing import Any
import pygame

try:
    from PIL import Image
except ImportError:
    Image = None

# este modulo corresponde a las construcciones en el terreno, no alterar ni borrar contenido

C_ARMORY_CEILING = (34, 30, 38)
C_ARMORY_WALL_DARK = (62, 42, 32)
C_ARMORY_WALL_MID = (98, 66, 46)
C_ARMORY_BEAM_DARK = (72, 46, 30)
C_ARMORY_BEAM_MID = (118, 76, 48)
C_ARMORY_BEAM_HI = (158, 108, 68)
C_ARMORY_STONE = (96, 92, 98)
C_ARMORY_STONE_DARK = (66, 62, 70)
C_ARMORY_FLOOR_DARK = (58, 40, 28)
C_ARMORY_FLOOR_MID = (92, 62, 40)
C_ARMORY_FLOOR_HI = (132, 90, 56)
C_ARMORY_TORCH_GLOW = (242, 178, 74)
C_ARMORY_FIRE = (252, 126, 42)
C_ARMORY_SHIELD_RED = (188, 52, 46)
C_ARMORY_SHIELD_WHT = (224, 214, 198)
C_ARMORY_STEEL = (156, 168, 182)
C_ARMORY_IRON = (74, 78, 86)

C_HALL_VAULT_DARK = (18, 22, 42)
C_HALL_PILLAR_DARK = (32, 44, 74)
C_HALL_PILLAR_MID = (64, 86, 122)
C_HALL_PILLAR_HI = (146, 172, 204)
C_HALL_SKY_TOP = (96, 124, 196)
C_HALL_SKY_MID = (214, 134, 152)
C_HALL_SUN_GLOW = (252, 204, 118)
C_HALL_MTN = (132, 118, 176)
C_HALL_BANNER_DARK = (92, 18, 28)
C_HALL_BANNER_RED = (168, 34, 42)
C_HALL_BANNER_TRIM = (232, 168, 76)
C_HALL_LANTERN_GLOW = (255, 176, 56)
C_HALL_LANTERN_CORE = (255, 240, 152)
C_HALL_CARPET_DARK = (108, 22, 34)
C_HALL_CARPET_RED = (176, 38, 46)
C_HALL_CARPET_LIT = (244, 136, 68)
C_HALL_FLOOR_DARK = (22, 30, 56)
C_HALL_FLOOR_MID = (44, 62, 98)
C_HALL_FLOOR_REFL = (158, 74, 78)

C_FIELD_SKY_TOP = (74, 184, 226)
C_FIELD_SKY_BOT = (178, 232, 240)
C_FIELD_SUN = (255, 236, 138)
C_FIELD_CLOUD = (244, 248, 252)
C_FIELD_CLOUD_SHADE = (198, 222, 236)
C_FIELD_HILL_FAR = (96, 178, 112)
C_FIELD_HILL_MID = (66, 152, 82)
C_FIELD_GRASS_LIGHT = (92, 186, 74)
C_FIELD_GRASS_MAIN = (62, 154, 54)
C_FIELD_GRASS_SOFT = (78, 170, 64)
C_FIELD_BUSH_HI = (104, 196, 82)
C_FIELD_BUSH_MID = (56, 144, 48)
C_FIELD_BUSH_SHADE = (44, 122, 42)
C_FIELD_TRUNK_MAIN = (128, 82, 42)
C_FIELD_TRUNK_SHADE = (92, 56, 28)
C_FIELD_PATH_LIGHT = (218, 192, 132)
C_FIELD_PATH_SHADE = (182, 154, 98)
C_FIELD_FLOWER_Y = (252, 222, 64)
C_FIELD_FLOWER_W = (248, 250, 252)
C_FIELD_FLOWER_P = (236, 128, 168)
C_FIELD_HOUSE_WALL = (242, 234, 214)
C_FIELD_HOUSE_SHADE = (198, 188, 168)
C_FIELD_HOUSE_ROOF = (196, 76, 56)
C_FIELD_HOUSE_ROOF_DARK = (148, 52, 38)
C_FIELD_HOUSE_WIN = (126, 206, 236)
C_FIELD_HOUSE_DOOR = (118, 76, 40)

C_FIELD_LAKE_SHORE = (198, 178, 124)
C_FIELD_LAKE_DEEP = (46, 134, 198)
C_FIELD_LAKE_MAIN = (78, 174, 226)
C_FIELD_LAKE_HI = (182, 236, 252)

C_SKY_TOP = (46, 178, 214)
C_SKY_BOT = (158, 226, 232)

C_WALL_HI = (244, 168, 92)
C_WALL_MID = (224, 134, 68)
C_WALL_SHADE = (176, 94, 52)
C_WALL_DARK = (118, 56, 36)
C_ARCH_VOID = (36, 34, 42)
C_ARCH_DEEP = (68, 36, 34)
C_PORTAL_STONE = (232, 184, 118)
C_PORTAL_SHADOW = (148, 98, 62)

C_SAND_LIGHT = (244, 214, 136)
C_SAND_MID = (222, 188, 108)
C_FLOOR_SLATE = (78, 112, 124)

C_ROCK_TOP = (152, 92, 64)
C_ROCK_FACE = (116, 66, 48)
C_ROCK_SHADE = (74, 40, 32)
C_OUTLINE = (24, 20, 26)
C_BORDER = (88, 102, 126)

C_NIGHT_SKY_TOP = (8, 34, 96)
C_NIGHT_SKY_MID = (16, 66, 148)
C_NIGHT_SKY_HOR = (36, 106, 184)
C_NIGHT_MIST = (68, 134, 204)
C_STAR_WHITE = (232, 244, 255)
C_STAR_CYAN = (120, 232, 238)
C_CLOUD_DARK = (20, 52, 118)
C_CLOUD_LIGHT = (44, 88, 162)
C_MOON_CORE = (248, 252, 255)
C_MOON_CRATER = (172, 204, 238)
C_MOON_GLOW_OUTER = (28, 86, 168)
C_MOON_GLOW = (98, 178, 236)

C_MTN_FAR_LIGHT = (72, 96, 168)
C_MTN_FAR_DARK = (44, 62, 124)
C_MTN_NEAR_LIGHT = (56, 74, 142)
C_MTN_NEAR_DARK = (32, 46, 102)
C_MTN_RIDGE_HI = (116, 144, 214)

C_LAKE_BASE = (54, 86, 158)
C_LAKE_SHORE = (94, 104, 168)
C_LAKE_SHIMMER = (218, 244, 255)
C_LAKE_RIPPLE = (126, 176, 228)

C_CLIFF_TOP = (36, 52, 118)
C_CLIFF_MID = (22, 32, 82)
C_CLIFF_DARK = (16, 24, 62)
C_CLIFF_RIM = (84, 112, 186)

C_SPFOREST_SKY_TOP = (16, 10, 28)
C_SPFOREST_SKY_MID = (44, 16, 78)
C_SPFOREST_SKY_HOR = (74, 28, 118)
C_SPFOREST_MOON_CORE = (255, 246, 178)
C_SPFOREST_MOON_GLOW = (152, 92, 198)
C_SPFOREST_HILL_FAR = (56, 22, 92)
C_SPFOREST_HILL_MID = (38, 16, 66)
C_SPFOREST_HILL_NEAR = (78, 52, 118)
C_SPFOREST_GROUND_DARK = (18, 10, 28)
C_SPFOREST_TREE = (10, 8, 14)
C_SPFOREST_GLOW = (255, 192, 86)


def _extend_hall_sides_pil(
    canvas: Any, ox: int, oy: int, fit_w: int, fit_h: int
) -> None:
    """Extiende muro y suelo de la habitación a los laterales sin recortar la escena central."""
    if Image is None:
        return
    cw, _ = canvas.size
    wall_h = max(1, int(fit_h * 0.72))
    floor_y0 = oy + wall_h
    floor_h = max(1, (oy + fit_h) - floor_y0)

    if ox > 0:
        wall_sample = canvas.crop((ox, oy, ox + 1, oy + wall_h))
        wall_ext = wall_sample.resize((ox, wall_h), Image.Resampling.NEAREST)
        canvas.paste(wall_ext, (0, oy))

        floor_sample = canvas.crop((ox, floor_y0, ox + 1, floor_y0 + floor_h))
        floor_ext = floor_sample.resize((ox, floor_h), Image.Resampling.NEAREST)
        canvas.paste(floor_ext, (0, floor_y0))

    right_x = ox + fit_w
    if right_x < cw:
        rw = cw - right_x
        r_edge = right_x - 1
        wall_sample = canvas.crop((r_edge, oy, right_x, oy + wall_h))
        wall_ext = wall_sample.resize((rw, wall_h), Image.Resampling.NEAREST)
        canvas.paste(wall_ext, (right_x, oy))

        floor_sample = canvas.crop((r_edge, floor_y0, right_x, floor_y0 + floor_h))
        floor_ext = floor_sample.resize((rw, floor_h), Image.Resampling.NEAREST)
        canvas.paste(floor_ext, (right_x, floor_y0))


def _extend_hall_sides_pygame(
    canvas: pygame.Surface, ox: int, oy: int, fit_w: int, fit_h: int
) -> None:
    cw, _ = canvas.get_size()
    wall_h = max(1, int(fit_h * 0.72))
    floor_y0 = oy + wall_h
    floor_h = max(1, (oy + fit_h) - floor_y0)

    if ox > 0:
        w_col = pygame.transform.scale(
            canvas.subsurface((ox, oy, 1, wall_h)), (ox, wall_h)
        )
        canvas.blit(w_col, (0, oy))
        f_col = pygame.transform.scale(
            canvas.subsurface((ox, floor_y0, 1, floor_h)), (ox, floor_h)
        )
        canvas.blit(f_col, (0, floor_y0))

    right_x = ox + fit_w
    if right_x < cw:
        rw = cw - right_x
        r_edge = right_x - 1
        w_col = pygame.transform.scale(
            canvas.subsurface((r_edge, oy, 1, wall_h)), (rw, wall_h)
        )
        canvas.blit(w_col, (right_x, oy))
        f_col = pygame.transform.scale(
            canvas.subsurface((r_edge, floor_y0, 1, floor_h)), (rw, floor_h)
        )
        canvas.blit(f_col, (right_x, floor_y0))


def pixelize_image_to_surface(
    image_path: str | None,
    target_w: int,
    target_h: int,
    pixel_scale: int = 4,
    fit_full: bool = False,
    pad_color: tuple[int, int, int] = (18, 22, 42),
    colors: int = 24,
) -> pygame.Surface | None:
    if not image_path or not os.path.isfile(image_path):
        return None
    try:
        scale = max(2, int(pixel_scale))
        if Image is not None:
            pil_img = Image.open(image_path).convert("RGB")
            low_w = max(80, target_w // scale)
            low_h = max(45, target_h // scale)

            if fit_full:
                src_w, src_h = pil_img.size
                ratio = min(low_w / max(1, src_w), low_h / max(1, src_h))
                fit_w = max(1, int(round(src_w * ratio)))
                fit_h = max(1, int(round(src_h * ratio)))
                resized = pil_img.resize(
                    (fit_w, fit_h), Image.Resampling.NEAREST
                )
                quant = resized.quantize(
                    colors=max(8, int(colors)),
                    method=Image.Quantize.MEDIANCUT,
                ).convert("RGB")
                canvas = Image.new("RGB", (low_w, low_h), pad_color)
                ox = (low_w - fit_w) // 2
                oy = (low_h - fit_h) // 2
                canvas.paste(quant, (ox, oy))
                _extend_hall_sides_pil(canvas, ox, oy, fit_w, fit_h)
                stretched = canvas.resize(
                    (target_w, target_h), Image.Resampling.NEAREST
                )
                return pygame.image.frombuffer(
                    stretched.tobytes(), (target_w, target_h), "RGB"
                ).convert()

            low = pil_img.resize((low_w, low_h), Image.Resampling.BILINEAR)
            quant = low.quantize(
                colors=max(8, int(colors)), method=Image.Quantize.MEDIANCUT
            ).convert("RGB")
            stretched = quant.resize(
                (target_w, target_h), Image.Resampling.NEAREST
            )
            return pygame.image.frombuffer(
                stretched.tobytes(), (target_w, target_h), "RGB"
            ).convert()

        raw_surf = pygame.image.load(image_path).convert()
        low_w = max(80, target_w // scale)
        low_h = max(45, target_h // scale)
        if fit_full:
            src_w, src_h = raw_surf.get_size()
            ratio = min(low_w / max(1, src_w), low_h / max(1, src_h))
            fit_w = max(1, int(round(src_w * ratio)))
            fit_h = max(1, int(round(src_h * ratio)))
            small = pygame.transform.scale(raw_surf, (fit_w, fit_h))
            canvas = pygame.Surface((low_w, low_h))
            canvas.fill(pad_color)
            ox = (low_w - fit_w) // 2
            oy = (low_h - fit_h) // 2
            canvas.blit(small, (ox, oy))
            _extend_hall_sides_pygame(canvas, ox, oy, fit_w, fit_h)
            return pygame.transform.scale(canvas, (target_w, target_h))

        small = pygame.transform.smoothscale(raw_surf, (low_w, low_h))
        return pygame.transform.scale(small, (target_w, target_h))
    except Exception:
        return None


def _draw_8bit_hall_lantern(
    low: pygame.Surface, lx: int, ly: int, radius: int = 4
) -> None:
    pygame.draw.circle(low, C_HALL_LANTERN_GLOW, (lx, ly), radius)
    pygame.draw.rect(low, C_HALL_LANTERN_CORE, (lx - 1, ly - 2, 3, 4))


def build_procedural_8bit_menu_hall(
    scene_w: int, scene_h: int, ground_y: int, pixel_size: int = 8
) -> pygame.Surface:
    p_size = max(6, int(pixel_size))
    pw = max(120, scene_w // p_size)
    ph = max(60, scene_h // p_size)
    p_ground = max(20, min(ph - 12, int(round(ground_y / p_size))))

    low = pygame.Surface((pw, ph))
    low.fill(C_HALL_VAULT_DARK)

    side_w = max(8, pw // 10)
    pygame.draw.rect(low, C_HALL_PILLAR_DARK, (0, 0, pw, p_ground))
    pygame.draw.rect(low, C_HALL_PILLAR_MID, (0, 0, side_w, p_ground))
    pygame.draw.rect(
        low, C_HALL_PILLAR_MID, (pw - side_w, 0, side_w, p_ground)
    )

    arch_y = max(3, int(p_ground * 0.12))
    pygame.draw.line(low, C_OUTLINE, (0, arch_y), (pw, arch_y), 1)
    for ax in range(side_w, pw - side_w, max(16, pw // 6)):
        pygame.draw.rect(low, C_HALL_PILLAR_HI, (ax, 0, 2, arch_y + 2))

    win_top = max(7, int(p_ground * 0.22))
    win_bot = max(win_top + 10, int(p_ground * 0.68))
    win_h = max(6, win_bot - win_top)
    inner_x = side_w + 6
    inner_w = max(48, pw - (side_w + 6) * 2)
    slot_w = inner_w / 3.0
    win_w = max(10, int(slot_w * 0.56))

    for idx in range(3):
        slot_left = inner_x + idx * slot_w
        wx = int(slot_left + (slot_w - win_w) * 0.5)

        for wy in range(win_top, win_bot):
            t = (wy - win_top) / max(1, win_h - 1)
            col = (
                int(
                    C_HALL_SKY_TOP[0]
                    + (C_HALL_SKY_MID[0] - C_HALL_SKY_TOP[0]) * t
                ),
                int(
                    C_HALL_SKY_TOP[1]
                    + (C_HALL_SKY_MID[1] - C_HALL_SKY_TOP[1]) * t
                ),
                int(
                    C_HALL_SKY_TOP[2]
                    + (C_HALL_SKY_MID[2] - C_HALL_SKY_TOP[2]) * t
                ),
            )
            pygame.draw.line(low, col, (wx, wy), (wx + win_w - 1, wy))

        sun_y = win_top + int(win_h * 0.70)
        pygame.draw.circle(
            low, C_HALL_SUN_GLOW, (wx + win_w // 2, sun_y), max(3, win_w // 3)
        )
        mtn_y = win_top + int(win_h * 0.76)
        pygame.draw.polygon(
            low,
            C_HALL_MTN,
            [
                (wx, win_bot),
                (wx + win_w // 2, mtn_y),
                (wx + win_w, win_bot),
            ],
        )

        pygame.draw.rect(
            low, C_OUTLINE, (wx - 2, win_top - 2, win_w + 4, win_h + 4), 1
        )
        pygame.draw.rect(
            low, C_HALL_PILLAR_HI, (wx - 1, win_top - 1, win_w + 2, 1)
        )
        pygame.draw.rect(
            low, C_HALL_PILLAR_HI, (wx - 1, win_bot, win_w + 2, 2)
        )

        bx = wx + win_w // 2
        bw = max(4, win_w // 2)
        bh = max(4, min(win_h - 3, int(win_h * 0.55)))
        pygame.draw.rect(
            low, C_OUTLINE, (bx - bw // 2 - 1, win_top, bw + 2, bh + 2)
        )
        pygame.draw.rect(
            low, C_HALL_BANNER_RED, (bx - bw // 2, win_top + 1, bw, bh)
        )
        pygame.draw.polygon(
            low,
            C_HALL_BANNER_RED,
            [
                (bx - bw // 2, win_top + bh + 1),
                (bx + bw // 2, win_top + bh + 1),
                (bx, win_top + bh + 3),
            ],
        )
        pygame.draw.line(
            low,
            C_HALL_BANNER_TRIM,
            (bx - bw // 2, win_top + 1),
            (bx + bw // 2, win_top + 1),
            1,
        )

    for px in (
        side_w - 2,
        int(inner_x + slot_w) - 2,
        int(inner_x + slot_w * 2) - 2,
        pw - side_w - 2,
    ):
        pygame.draw.rect(low, C_OUTLINE, (px - 1, 0, 5, p_ground))
        pygame.draw.rect(low, C_HALL_PILLAR_MID, (px, 0, 3, p_ground))
        pygame.draw.rect(low, C_HALL_PILLAR_HI, (px, 0, 1, p_ground))

    for lx in (
        max(3, side_w // 2),
        side_w + 3,
        pw - side_w - 4,
        min(pw - 4, pw - side_w // 2),
    ):
        ly = max(8, int(p_ground * 0.45))
        _draw_8bit_hall_lantern(low, lx, ly, radius=4)

    for tx in (pw // 4, (pw * 3) // 4):
        pygame.draw.line(low, C_OUTLINE, (tx, 0), (tx, 4), 1)
        _draw_8bit_hall_lantern(low, tx, 6, radius=3)

    carpet_w = max(36, int(pw * 0.56))
    carpet_x = pw // 2 - carpet_w // 2
    carpet_h = max(4, min(8, max(4, (ph - p_ground) // 2)))
    pygame.draw.rect(
        low, C_OUTLINE, (carpet_x - 1, p_ground - 2, carpet_w + 2, carpet_h + 2)
    )
    pygame.draw.rect(
        low, C_HALL_CARPET_RED, (carpet_x, p_ground - 1, carpet_w, carpet_h)
    )
    pygame.draw.rect(
        low,
        C_HALL_CARPET_DARK,
        (carpet_x + 2, p_ground, carpet_w - 4, max(1, carpet_h - 2)),
        1,
    )
    pygame.draw.rect(
        low,
        C_HALL_CARPET_LIT,
        (pw // 2 - 5, p_ground - 1, 10, max(2, carpet_h - 1)),
    )

    floor_top = p_ground + carpet_h - 1
    pygame.draw.rect(
        low, C_HALL_FLOOR_DARK, (0, floor_top, pw, max(2, ph - floor_top))
    )
    for fy in range(p_ground, ph, 3):
        pygame.draw.line(low, C_OUTLINE, (0, fy), (pw, fy), 1)
        for fx in range(0, pw, 8):
            if (
                carpet_x - 4 <= fx <= carpet_x + carpet_w + 4
                and fy < p_ground + carpet_h + 6
            ):
                pygame.draw.rect(low, C_HALL_FLOOR_REFL, (fx + 1, fy + 1, 3, 1))
            elif (fx // 8 + fy // 3) % 2 == 0:
                pygame.draw.rect(low, C_HALL_FLOOR_MID, (fx + 1, fy + 1, 3, 1))
            pygame.draw.line(
                low, C_OUTLINE, (fx, fy), (fx, min(ph - 1, fy + 2)), 1
            )

    return pygame.transform.scale(low, (scene_w, scene_h))


def build_procedural_8bit_menu_armory(
    scene_w: int, scene_h: int, ground_y: int, pixel_size: int = 4
) -> pygame.Surface:
    pw = max(240, scene_w // pixel_size)
    ph = max(90, scene_h // pixel_size)
    p_ground = max(20, int(round(ground_y / pixel_size)))

    low = pygame.Surface((pw, ph))
    low.fill(C_ARMORY_WALL_DARK)

    ceiling_h = max(10, int(p_ground * 0.25))
    pygame.draw.rect(low, C_ARMORY_CEILING, (0, 0, pw, ceiling_h))
    for x in range(0, pw, 16):
        pygame.draw.line(low, C_ARMORY_BEAM_DARK, (x, 0), (x + 12, ceiling_h), 1)

    wall_bot = max(ceiling_h + 10, p_ground - 4)
    pygame.draw.rect(
        low, C_ARMORY_WALL_MID, (0, ceiling_h, pw // 2, wall_bot - ceiling_h)
    )
    for wy in range(ceiling_h + 3, wall_bot, 4):
        pygame.draw.line(low, C_ARMORY_WALL_DARK, (0, wy), (pw // 2, wy), 1)

    stone_x = int(pw * 0.26)
    stone_w = max(28, pw // 6)
    pygame.draw.rect(
        low,
        C_ARMORY_STONE_DARK,
        (stone_x, ceiling_h, stone_w, wall_bot - ceiling_h),
    )
    for sy in range(ceiling_h + 2, wall_bot - 2, 5):
        for sx in range(stone_x + 1, stone_x + stone_w - 3, 7):
            pygame.draw.rect(low, C_ARMORY_STONE, (sx, sy, 6, 4))

    glow_cx = stone_x + stone_w // 2
    glow_cy = ceiling_h + (wall_bot - ceiling_h) // 3
    pygame.draw.circle(low, C_ARMORY_TORCH_GLOW, (glow_cx, glow_cy), 12)
    pygame.draw.circle(low, C_ARMORY_FIRE, (glow_cx, glow_cy), 5)

    furnace_x = int(pw * 0.78)
    furnace_y = max(ceiling_h + 8, wall_bot - 22)
    pygame.draw.rect(low, C_ARMORY_STONE_DARK, (furnace_x, furnace_y, 24, 22))
    pygame.draw.rect(low, C_ARMORY_FIRE, (furnace_x + 6, furnace_y + 8, 12, 12))
    pygame.draw.circle(
        low, C_ARMORY_TORCH_GLOW, (furnace_x + 12, furnace_y + 10), 5
    )

    shield_x = max(14, pw // 10)
    shield_y = ceiling_h + (wall_bot - ceiling_h) // 3
    pygame.draw.circle(low, C_ARMORY_IRON, (shield_x, shield_y), 8)
    pygame.draw.circle(low, C_ARMORY_SHIELD_RED, (shield_x, shield_y), 7)
    pygame.draw.rect(
        low, C_ARMORY_SHIELD_WHT, (shield_x - 7, shield_y, 7, 7)
    )
    pygame.draw.rect(
        low, C_ARMORY_SHIELD_WHT, (shield_x, shield_y - 7, 7, 7)
    )
    pygame.draw.circle(low, C_ARMORY_STEEL, (shield_x, shield_y), 2)

    rack_x = shield_x + 12
    rack_y = wall_bot - 14
    pygame.draw.rect(low, C_ARMORY_BEAM_MID, (rack_x, rack_y, 26, 14))
    for idx in range(4):
        sx = rack_x + 4 + idx * 5
        pygame.draw.rect(low, C_ARMORY_STEEL, (sx, rack_y - 9, 2, 9))
        pygame.draw.rect(low, C_ARMORY_BEAM_HI, (sx - 1, rack_y - 1, 4, 2))

    for idx in range(4):
        lx = stone_x + 5 + idx * 5
        pygame.draw.line(
            low, C_ARMORY_BEAM_MID, (lx, wall_bot - 2), (lx, ceiling_h + 6), 1
        )
        pygame.draw.rect(low, C_ARMORY_STEEL, (lx - 1, ceiling_h + 4, 3, 4))

    pillar_x = int(pw * 0.48)
    pygame.draw.rect(
        low, C_ARMORY_BEAM_DARK, (pillar_x, ceiling_h, 7, ph - ceiling_h)
    )
    pygame.draw.rect(
        low, C_ARMORY_BEAM_MID, (pillar_x + 1, ceiling_h, 4, ph - ceiling_h)
    )
    pygame.draw.rect(
        low, C_ARMORY_BEAM_HI, (pillar_x + 2, ceiling_h, 1, ph - ceiling_h)
    )
    pygame.draw.rect(low, C_ARMORY_BEAM_MID, (0, ceiling_h + 4, pw, 4))

    pygame.draw.rect(
        low, C_ARMORY_FLOOR_DARK, (0, p_ground - 2, pw, ph - (p_ground - 2))
    )
    for fy in range(p_ground - 2, ph, 4):
        col = C_ARMORY_FLOOR_MID if (fy // 4) % 2 == 0 else C_ARMORY_FLOOR_HI
        pygame.draw.rect(low, col, (0, fy, pw, 3))
        pygame.draw.line(low, C_ARMORY_FLOOR_DARK, (0, fy + 3), (pw, fy + 3), 1)

    return pygame.transform.scale(low, (scene_w, scene_h))


def _draw_8bit_tree(
    low: pygame.Surface, tx: int, base_y: int, scale: float = 1.0
) -> None:
    trunk_w = max(2, int(round(3 * scale)))
    trunk_h = max(4, int(round(7 * scale)))
    tr_x = tx - trunk_w // 2
    tr_y = base_y - trunk_h

    pygame.draw.rect(low, C_FIELD_TRUNK_MAIN, (tr_x, tr_y, trunk_w, trunk_h))
    pygame.draw.rect(
        low,
        C_FIELD_TRUNK_SHADE,
        (tr_x + trunk_w - 1, tr_y, 1, trunk_h),
    )

    r_main = max(4, int(round(6 * scale)))
    r_sub = max(3, int(round(4 * scale)))
    cy = tr_y - r_main + 2

    pygame.draw.circle(low, C_FIELD_BUSH_SHADE, (tx, cy + 2), r_main)
    pygame.draw.circle(low, C_FIELD_BUSH_MID, (tx, cy), r_main)
    pygame.draw.circle(
        low, C_FIELD_BUSH_MID, (tx - max(2, r_main - 2), cy + 1), r_sub
    )
    pygame.draw.circle(
        low, C_FIELD_BUSH_MID, (tx + max(2, r_main - 2), cy + 1), r_sub
    )
    pygame.draw.circle(
        low,
        C_FIELD_BUSH_HI,
        (tx - max(1, r_main // 3), cy - max(1, r_main // 3)),
        max(2, r_sub - 1),
    )


def _draw_8bit_distant_house(low: pygame.Surface, hx: int, base_y: int) -> None:
    wall_w = 12
    wall_h = 7
    wx = hx - wall_w // 2
    wy = base_y - wall_h

    pygame.draw.rect(low, C_FIELD_HOUSE_WALL, (wx, wy, wall_w, wall_h))
    pygame.draw.rect(
        low, C_FIELD_HOUSE_SHADE, (wx + wall_w - 3, wy, 3, wall_h)
    )

    roof_pts = [
        (wx - 2, wy),
        (hx, wy - 5),
        (wx + wall_w + 2, wy),
    ]
    pygame.draw.polygon(low, C_FIELD_HOUSE_ROOF, roof_pts)
    pygame.draw.line(
        low, C_FIELD_HOUSE_ROOF_DARK, (hx, wy - 5), (wx + wall_w + 2, wy), 1
    )

    pygame.draw.rect(low, C_FIELD_HOUSE_DOOR, (wx + 2, wy + 3, 2, 4))
    pygame.draw.rect(low, C_FIELD_HOUSE_WIN, (wx + 6, wy + 2, 2, 2))


def _draw_8bit_field_lake(
    low: pygame.Surface, lx: int, ly: int, rx: int, ry: int
) -> None:
    pygame.draw.ellipse(
        low,
        C_FIELD_LAKE_SHORE,
        (lx - rx - 2, ly - ry - 1, (rx + 2) * 2, (ry + 1) * 2),
    )
    pygame.draw.ellipse(low, C_FIELD_LAKE_DEEP, (lx - rx, ly - ry, rx * 2, ry * 2))
    pygame.draw.ellipse(
        low,
        C_FIELD_LAKE_MAIN,
        (
            lx - int(rx * 0.88),
            ly - int(ry * 0.78),
            int(rx * 1.76),
            int(ry * 1.50),
        ),
    )
    for dy in range(-max(1, ry // 2), max(2, ry // 2)):
        span = max(2, int(rx * 0.55) - abs(dy) * 2)
        for ox in range(-span, span + 1, 3):
            px = lx + ox
            py = ly + dy
            if 0 <= px < low.get_width() and 0 <= py < low.get_height():
                low.set_at((px, py), C_FIELD_LAKE_HI)


def build_procedural_8bit_green_field(
    scene_w: int, scene_h: int, ground_y: int, pixel_size: int = 4
) -> pygame.Surface:
    pw = max(240, scene_w // pixel_size)
    ph = max(90, scene_h // pixel_size)
    p_ground = max(20, int(round(ground_y / pixel_size)))

    low = pygame.Surface((pw, ph))
    low.fill(C_FIELD_GRASS_MAIN)
    rng = random.Random(1080)

    sky_h = max(12, int(p_ground * 0.62))
    for y in range(sky_h):
        t = y / sky_h
        r = int(C_FIELD_SKY_TOP[0] + (C_FIELD_SKY_BOT[0] - C_FIELD_SKY_TOP[0]) * t)
        g = int(C_FIELD_SKY_TOP[1] + (C_FIELD_SKY_BOT[1] - C_FIELD_SKY_TOP[1]) * t)
        b = int(C_FIELD_SKY_TOP[2] + (C_FIELD_SKY_BOT[2] - C_FIELD_SKY_TOP[2]) * t)
        pygame.draw.line(low, (r, g, b), (0, y), (pw, y))

    sun_x = int(pw * 0.16)
    sun_y = max(10, sky_h // 4)
    pygame.draw.circle(low, C_FIELD_SUN, (sun_x, sun_y), 7)

    cloud_span = max(76, pw // 7)
    for cx in range(22, pw - 20, cloud_span):
        cy = rng.randint(6, max(12, sky_h // 2))
        cw = rng.randint(18, 28)
        pygame.draw.rect(low, C_FIELD_CLOUD_SHADE, (cx, cy + 3, cw, 2))
        pygame.draw.rect(low, C_FIELD_CLOUD, (cx + 2, cy, max(8, cw - 4), 3))
        pygame.draw.rect(low, C_FIELD_CLOUD, (cx + cw // 3, cy - 2, 7, 2))

    far_base_y = max(14, sky_h - 6)
    for x in range(0, pw, 2):
        wave1 = math.sin(x * 0.022 + 0.4) * 6.0 + math.cos(x * 0.011) * 4.0
        y1 = min(p_ground, int(far_base_y - wave1))
        h1 = max(1, p_ground - y1 + 2)
        pygame.draw.rect(low, C_FIELD_HILL_FAR, (x, y1, 2, h1))

    mid_base_y = max(18, sky_h + 2)
    for x in range(0, pw, 2):
        wave2 = math.cos(x * 0.018 - 0.8) * 5.0 + math.sin(x * 0.009 + 1.2) * 3.0
        y2 = min(p_ground, int(mid_base_y - wave2))
        h2 = max(1, p_ground - y2 + 2)
        pygame.draw.rect(low, C_FIELD_HILL_MID, (x, y2, 2, h2))

    house_span = max(210, pw // 4)
    for hx in range(house_span // 2, pw - 24, house_span):
        wave2 = math.cos(hx * 0.018 - 0.8) * 5.0 + math.sin(hx * 0.009 + 1.2) * 3.0
        hy = min(p_ground, int(mid_base_y - wave2))
        _draw_8bit_distant_house(low, hx, hy)

    tree_span = max(58, pw // 13)
    for idx, tx in enumerate(range(24, pw - 16, tree_span)):
        jitter_x = tx + rng.randint(-6, 6)
        wave2 = (
            math.cos(jitter_x * 0.018 - 0.8) * 5.0
            + math.sin(jitter_x * 0.009 + 1.2) * 3.0
        )
        hill_y = min(p_ground, int(mid_base_y - wave2))
        tree_base_y = min(p_ground, max(hill_y + 3, p_ground - rng.randint(0, 6)))
        scale = 0.82 if idx % 3 == 0 else (1.12 if idx % 4 == 1 else 1.0)
        _draw_8bit_tree(low, jitter_x, tree_base_y, scale=scale)

    pygame.draw.rect(low, C_FIELD_GRASS_LIGHT, (0, p_ground - 3, pw, 3))
    pygame.draw.rect(
        low, C_FIELD_GRASS_MAIN, (0, p_ground, pw, max(2, ph - p_ground))
    )
    pygame.draw.rect(
        low,
        C_FIELD_GRASS_SOFT,
        (0, p_ground + 6, pw, max(1, ph - (p_ground + 6))),
    )

    lake_y = min(ph - 6, p_ground + 9)
    lake_rx = max(14, min(26, pw // 28))
    lake_ry = max(3, min(6, max(4, (ph - p_ground) // 5)))
    lake_span = max(180, pw // 3)
    for lx in range(lake_span // 2, pw - lake_rx - 8, lake_span):
        _draw_8bit_field_lake(low, lx, lake_y, lake_rx, lake_ry)

    path_y = min(ph - 8, p_ground + 2)
    pygame.draw.rect(low, C_FIELD_PATH_SHADE, (0, path_y + 2, pw, 2))
    pygame.draw.rect(low, C_FIELD_PATH_LIGHT, (0, path_y, pw, 2))

    bush_span = max(34, pw // 22)
    for bx in range(14, pw - 12, bush_span):
        by = (
            p_ground - 1
            if (bx // bush_span) % 2 == 0
            else min(ph - 4, path_y + 4)
        )
        bw = rng.randint(6, 10)
        pygame.draw.rect(low, C_FIELD_BUSH_SHADE, (bx, by + 1, bw, 2))
        pygame.draw.rect(
            low, C_FIELD_BUSH_MID, (bx + 1, by, max(3, bw - 2), 2)
        )
        pygame.draw.rect(
            low, C_FIELD_BUSH_HI, (bx + 1, by - 1, max(2, bw // 2), 1)
        )

    flower_palette = (C_FIELD_FLOWER_Y, C_FIELD_FLOWER_W, C_FIELD_FLOWER_P)
    for gx in range(5, pw - 4, 8):
        gy = rng.randint(max(2, p_ground - 6), min(ph - 2, p_ground + 15))
        low.set_at((gx, gy), C_FIELD_GRASS_LIGHT)
        if gx % 24 == 13:
            f_col = flower_palette[(gx // 24) % len(flower_palette)]
            low.set_at((gx + 1, gy - 1), f_col)

    return pygame.transform.scale(low, (scene_w, scene_h))


def build_procedural_8bit_amphitheater(
    scene_w: int, scene_h: int, ground_y: int, pixel_size: int = 4
) -> pygame.Surface:
    pw = max(240, scene_w // pixel_size)
    ph = max(90, scene_h // pixel_size)
    p_ground = max(20, int(round(ground_y / pixel_size)))

    low = pygame.Surface((pw, ph))

    sky_h = max(1, int(p_ground * 0.56))
    for y in range(sky_h):
        t = y / sky_h
        r = int(C_SKY_TOP[0] + (C_SKY_BOT[0] - C_SKY_TOP[0]) * t)
        g = int(C_SKY_TOP[1] + (C_SKY_BOT[1] - C_SKY_TOP[1]) * t)
        b = int(C_SKY_TOP[2] + (C_SKY_BOT[2] - C_SKY_TOP[2]) * t)
        pygame.draw.line(low, (r, g, b), (0, y), (pw, y))

    wall_top_center = int(sky_h * 0.66)
    wall_bot_y = int(p_ground * 0.84)
    for x in range(0, pw, 2):
        nx = (x - pw * 0.5) / (pw * 0.5)
        top_y = int(wall_top_center - (nx * nx) * (sky_h * 0.42))
        col = (
            C_WALL_HI
            if nx > 0.1
            else (C_WALL_SHADE if nx < -0.55 else C_WALL_MID)
        )
        pygame.draw.rect(
            low, col, (x, top_y, 2, max(1, wall_bot_y - top_y))
        )
        pygame.draw.rect(low, C_OUTLINE, (x, top_y, 2, 1))

    win_cols = max(15, pw // 28)
    for i in range(win_cols):
        tx = (i + 0.5) / win_cols
        wx = int(tx * (pw - 16)) + 6
        nx = (wx - pw * 0.5) / (pw * 0.5)
        wy = int(wall_top_center - (nx * nx) * (sky_h * 0.42)) + 5
        pygame.draw.rect(low, C_OUTLINE, (wx - 1, wy - 1, 7, 6))
        pygame.draw.rect(low, C_SKY_BOT, (wx, wy, 5, 4))

    upper_arch_y = int(wall_top_center + 14)
    lower_arch_y = int(wall_top_center + 33)
    arch_spacing = 18
    arch_w = 9
    arch_h = 11

    for level_y in (upper_arch_y, lower_arch_y):
        for x in range(4, pw - 4, arch_spacing):
            nx = (x - pw * 0.5) / (pw * 0.5)
            curve_dy = int((nx * nx) * 6)
            ay = level_y - curve_dy
            pygame.draw.rect(
                low, C_WALL_HI, (x + arch_w, ay - 1, 4, arch_h + 2)
            )
            pygame.draw.rect(
                low, C_WALL_SHADE, (x + arch_w + 3, ay - 1, 2, arch_h + 2)
            )
            pygame.draw.rect(low, C_OUTLINE, (x, ay, arch_w, arch_h))
            pygame.draw.rect(
                low, C_ARCH_VOID, (x + 1, ay + 2, arch_w - 2, arch_h - 2)
            )
            pygame.draw.rect(low, C_ARCH_DEEP, (x + 2, ay + 1, arch_w - 4, 2))

    bal_y = lower_arch_y - 4
    pygame.draw.rect(low, C_WALL_HI, (0, bal_y, pw, 3))
    for bx in range(2, pw, 4):
        pygame.draw.rect(low, C_WALL_SHADE, (bx, bal_y, 1, 3))

    gate_w = 34
    gate_h = 34
    gate_x = pw // 2 - gate_w // 2
    gate_y = wall_bot_y - gate_h + 2
    pygame.draw.rect(
        low, C_OUTLINE, (gate_x - 2, gate_y - 3, gate_w + 4, gate_h + 3)
    )
    pygame.draw.rect(low, C_PORTAL_STONE, (gate_x, gate_y, gate_w, gate_h))
    pygame.draw.rect(
        low, C_PORTAL_SHADOW, (gate_x + gate_w - 6, gate_y, 6, gate_h)
    )
    pygame.draw.rect(low, C_WALL_HI, (gate_x - 3, gate_y - 4, gate_w + 6, 4))

    door_w = 14
    door_h = 20
    door_x = pw // 2 - door_w // 2
    door_y = gate_y + gate_h - door_h
    pygame.draw.rect(
        low, C_OUTLINE, (door_x - 1, door_y - 1, door_w + 2, door_h + 1)
    )
    pygame.draw.rect(
        low, C_ARCH_DEEP, (door_x, door_y + 4, door_w, door_h - 4)
    )
    pygame.draw.circle(low, C_ARCH_DEEP, (pw // 2, door_y + 5), door_w // 2)

    for step in range(6):
        sy = wall_bot_y + step * 2
        if sy >= p_ground:
            break
        left_w = max(10, pw // 2 - gate_w // 2 - step * 8)
        pygame.draw.rect(
            low,
            C_WALL_SHADE if step % 2 == 0 else C_WALL_MID,
            (0, sy, left_w, 2),
        )
        right_start = min(pw, pw // 2 + gate_w // 2 + step * 8)
        if right_start < pw:
            pygame.draw.rect(
                low,
                C_WALL_HI if step % 2 == 0 else C_WALL_MID,
                (right_start, sy, pw - right_start, 2),
            )

    pygame.draw.rect(
        low, C_FLOOR_SLATE, (0, p_ground - 4, pw, ph - (p_ground - 4))
    )
    sand_center_x = int(pw * 0.56)
    sand_center_y = int(p_ground + (ph - p_ground) * 0.42)
    sand_rx = int(pw * 0.46)
    sand_ry = int((ph - p_ground) * 0.46)
    pygame.draw.ellipse(
        low,
        C_SAND_MID,
        (
            sand_center_x - sand_rx,
            sand_center_y - sand_ry,
            sand_rx * 2,
            sand_ry * 2,
        ),
    )
    pygame.draw.ellipse(
        low,
        C_SAND_LIGHT,
        (
            sand_center_x - int(sand_rx * 0.92),
            sand_center_y - int(sand_ry * 0.85),
            int(sand_rx * 1.84),
            int(sand_ry * 1.70),
        ),
    )

    rng = random.Random(2026)
    for _ in range(max(14, pw // 24)):
        rx = rng.randint(pw // 5, int(pw * 0.85))
        ry = rng.randint(p_ground + 2, ph - 8)
        pygame.draw.line(
            low, C_SAND_MID, (rx, ry), (rx + rng.randint(4, 10), ry), 1
        )

    rock_specs = [
        (0, ph - 26, 36, 26),
        (36, ph - 16, 26, 16),
        (68, ph - 11, 20, 11),
        (pw - 88, ph - 11, 20, 11),
        (pw - 62, ph - 16, 26, 16),
        (pw - 36, ph - 28, 36, 28),
    ]
    for rx, ry, rw, rh in rock_specs:
        pygame.draw.rect(low, C_OUTLINE, (rx - 1, ry - 1, rw + 2, rh + 2))
        pygame.draw.rect(low, C_ROCK_FACE, (rx, ry, rw, rh))
        pygame.draw.rect(low, C_ROCK_TOP, (rx, ry, rw, 4))
        pygame.draw.rect(
            low, C_ROCK_SHADE, (rx + rw - 6, ry + 4, 6, max(1, rh - 4))
        )

    return pygame.transform.scale(low, (scene_w, scene_h))


def build_procedural_8bit_ocean(
    scene_w: int, scene_h: int, ground_y: int, pixel_size: int = 4
) -> pygame.Surface:
    pw = max(240, scene_w // pixel_size)
    ph = max(90, scene_h // pixel_size)
    p_ground = max(20, int(round(ground_y / pixel_size)))

    low = pygame.Surface((pw, ph))
    rng = random.Random(3363)

    horizon_y = max(14, int(p_ground * 0.64))
    for y in range(horizon_y):
        t = y / horizon_y
        if t < 0.65:
            k = t / 0.65
            col = (
                int(
                    C_NIGHT_SKY_TOP[0]
                    + (C_NIGHT_SKY_MID[0] - C_NIGHT_SKY_TOP[0]) * k
                ),
                int(
                    C_NIGHT_SKY_TOP[1]
                    + (C_NIGHT_SKY_MID[1] - C_NIGHT_SKY_TOP[1]) * k
                ),
                int(
                    C_NIGHT_SKY_TOP[2]
                    + (C_NIGHT_SKY_MID[2] - C_NIGHT_SKY_TOP[2]) * k
                ),
            )
        else:
            k = (t - 0.65) / 0.35
            col = (
                int(
                    C_NIGHT_SKY_MID[0]
                    + (C_NIGHT_SKY_HOR[0] - C_NIGHT_SKY_MID[0]) * k
                ),
                int(
                    C_NIGHT_SKY_MID[1]
                    + (C_NIGHT_SKY_HOR[1] - C_NIGHT_SKY_MID[1]) * k
                ),
                int(
                    C_NIGHT_SKY_MID[2]
                    + (C_NIGHT_SKY_HOR[2] - C_NIGHT_SKY_MID[2]) * k
                ),
            )
        pygame.draw.line(low, col, (0, y), (pw, y))

    star_count = max(65, pw // 3)
    for _ in range(star_count):
        sx = rng.randint(2, pw - 3)
        sy = rng.randint(2, max(4, horizon_y - 6))
        scol = C_STAR_CYAN if rng.random() < 0.16 else C_STAR_WHITE
        low.set_at((sx, sy), scol)
        if rng.random() < 0.14 and 2 < sx < pw - 3 and 2 < sy < horizon_y - 4:
            low.set_at((sx + 1, sy), scol)
            low.set_at((sx - 1, sy), scol)
            low.set_at((sx, sy + 1), scol)
            low.set_at((sx, sy - 1), scol)

    cloud_span = max(85, pw // 6)
    for cx in range(18, pw - 18, cloud_span):
        cy = rng.randint(max(6, horizon_y // 4), max(12, horizon_y - 16))
        cw = rng.randint(18, 30)
        pygame.draw.rect(low, C_CLOUD_DARK, (cx, cy + 2, cw, 3))
        pygame.draw.rect(low, C_CLOUD_LIGHT, (cx + 3, cy, max(8, cw - 6), 2))
        pygame.draw.rect(low, C_CLOUD_LIGHT, (cx + cw // 3, cy - 2, 7, 2))

    for _ in range(max(6, pw // 85)):
        gx = rng.randint(12, pw - 13)
        gy = rng.randint(8, max(14, horizon_y - 8))
        pygame.draw.circle(low, C_NIGHT_SKY_HOR, (gx, gy), 6)
        pygame.draw.circle(low, C_STAR_CYAN, (gx, gy), 2)

    moon_x = int(pw * 0.72)
    moon_y = max(14, int(horizon_y * 0.40))
    moon_r = max(7, min(14, ph // 14))
    pygame.draw.circle(low, C_MOON_GLOW_OUTER, (moon_x, moon_y), moon_r + 6)
    pygame.draw.circle(low, C_MOON_GLOW, (moon_x, moon_y), moon_r + 3)
    pygame.draw.circle(low, C_MOON_CORE, (moon_x, moon_y), moon_r)
    for dx, dy, cr in (
        (-moon_r // 3, -moon_r // 4, 2),
        (moon_r // 4, -moon_r // 5, 1),
        (-moon_r // 5, moon_r // 3, 2),
        (moon_r // 3, moon_r // 4, 1),
        (0, -moon_r // 2, 1),
    ):
        pygame.draw.circle(low, C_MOON_CRATER, (moon_x + dx, moon_y + dy), cr)

    far_step = max(48, pw // 9)
    for x_start in range(-far_step, pw + far_step, far_step):
        cx = x_start + far_step // 2
        peak_h = rng.randint(12, max(18, int(horizon_y * 0.42)))
        top_y = max(10, horizon_y - peak_h)
        half_w = int(far_step * 0.65)
        pygame.draw.polygon(
            low,
            C_MTN_FAR_LIGHT,
            [(cx, top_y), (cx + half_w, horizon_y), (cx, horizon_y)],
        )
        pygame.draw.polygon(
            low,
            C_MTN_FAR_DARK,
            [(cx, top_y), (cx - half_w, horizon_y), (cx, horizon_y)],
        )

    peak_span = max(70, pw // 5)
    for idx, x_start in enumerate(
        range(-peak_span // 2, pw + peak_span, peak_span)
    ):
        cx = x_start + peak_span // 2
        peak_h = rng.randint(17, max(24, int(horizon_y * 0.58)))
        top_y = max(8, horizon_y - peak_h)
        half_w = int(peak_span * 0.58)
        left_x = cx - half_w
        right_x = cx + half_w

        light_poly = [(cx, top_y), (right_x, horizon_y), (cx, horizon_y)]
        shade_poly = [(cx, top_y), (left_x, horizon_y), (cx, horizon_y)]
        pygame.draw.polygon(
            low,
            C_MTN_FAR_LIGHT if idx % 2 == 0 else C_MTN_NEAR_LIGHT,
            light_poly,
        )
        pygame.draw.polygon(
            low,
            C_MTN_FAR_DARK if idx % 2 == 0 else C_MTN_NEAR_DARK,
            shade_poly,
        )
        pygame.draw.line(
            low,
            C_MTN_RIDGE_HI,
            (cx, top_y),
            (
                min(pw - 1, cx + half_w // 2),
                min(horizon_y, top_y + peak_h // 2),
            ),
            1,
        )

    if horizon_y - 2 >= 0:
        pygame.draw.line(
            low, C_NIGHT_MIST, (0, horizon_y - 2), (pw, horizon_y - 2), 1
        )
        pygame.draw.line(
            low, C_LAKE_SHORE, (0, horizon_y - 1), (pw, horizon_y - 1), 1
        )

    water_top = horizon_y
    water_bot = max(water_top + 4, p_ground - 2)
    lake_h = max(6, water_bot - water_top + 2)
    pygame.draw.rect(low, C_LAKE_BASE, (0, water_top, pw, lake_h))
    pygame.draw.rect(low, C_LAKE_SHORE, (0, water_bot - 1, pw, 2))

    for ry in range(water_top + 1, water_bot, 2):
        spread = 3 + (ry - water_top) // 2
        for rx in range(moon_x - spread * 2, moon_x + spread * 2 + 1, 2):
            if 0 <= rx < pw:
                dist_m = abs(rx - moon_x)
                if dist_m <= spread and rng.random() < 0.78:
                    low.set_at((rx, ry), C_LAKE_SHIMMER)
                elif dist_m <= spread * 2 and rng.random() < 0.35:
                    low.set_at((rx, ry), C_LAKE_RIPPLE)

    water_rock_step = max(36, pw // 13)
    for rx in range(16, pw - 16, water_rock_step):
        jitter_x = rx + rng.randint(-8, 8)
        rw = rng.randint(6, 13)
        rh = rng.randint(3, min(7, max(3, water_bot - water_top - 1)))
        ry = max(water_top + 1, water_bot - rh)
        poly = [
            (jitter_x, water_bot),
            (jitter_x + 1, ry + 1),
            (jitter_x + rw // 2, ry),
            (jitter_x + rw - 1, ry + 2),
            (jitter_x + rw, water_bot),
        ]
        pygame.draw.polygon(low, C_OUTLINE, poly)
        pygame.draw.polygon(low, C_CLIFF_MID, poly)
        pygame.draw.line(
            low,
            C_CLIFF_RIM,
            (jitter_x + 1, ry + 1),
            (jitter_x + rw // 2, ry),
            1,
        )
        pygame.draw.rect(
            low,
            C_CLIFF_DARK,
            (
                jitter_x + rw // 2,
                ry + 1,
                max(1, rw // 2),
                max(1, water_bot - ry - 1),
            ),
        )
        if jitter_x - 3 >= 0:
            low.set_at((jitter_x - 2, water_bot - 1), C_LAKE_RIPPLE)
        if jitter_x + rw + 2 < pw:
            low.set_at((jitter_x + rw + 1, water_bot - 1), C_LAKE_SHIMMER)

    pygame.draw.rect(low, C_CLIFF_TOP, (0, p_ground - 2, pw, 4))
    pygame.draw.rect(low, C_CLIFF_RIM, (0, p_ground - 2, pw, 1))
    pygame.draw.rect(
        low, C_CLIFF_MID, (0, p_ground + 2, pw, ph - (p_ground + 2))
    )

    return pygame.transform.scale(low, (scene_w, scene_h))


def _draw_8bit_dead_tree(
    low: pygame.Surface,
    tx: int,
    base_y: int,
    height_px: int,
    scale: float = 1.0,
    rng: random.Random | None = None,
) -> None:
    pw = low.get_width()
    ph = low.get_height()
    trunk_w = max(2, int(round(3 * scale)))
    top_y = max(4, base_y - height_px)
    fork_y = top_y + max(5, int(height_px * 0.42))

    pygame.draw.rect(
        low,
        C_SPFOREST_TREE,
        (tx - trunk_w // 2, fork_y, trunk_w, max(2, base_y - fork_y)),
    )
    pygame.draw.line(
        low,
        C_SPFOREST_TREE,
        (tx, fork_y + 2),
        (tx - max(3, int(round(6 * scale))), top_y + 3),
        max(1, trunk_w - 1),
    )
    pygame.draw.line(
        low,
        C_SPFOREST_TREE,
        (tx, fork_y + 1),
        (tx + max(3, int(round(6 * scale))), top_y + 2),
        max(1, trunk_w - 1),
    )
    pygame.draw.line(
        low,
        C_SPFOREST_TREE,
        (tx, fork_y),
        (tx + rng.randint(-2, 2) if rng else tx, top_y),
        max(1, trunk_w - 1),
    )

    branch_span = max(4, int(round(7 * scale)))
    for side in (-1, 1):
        bx = tx + side * branch_span
        by = fork_y + max(2, int(height_px * 0.14))
        pygame.draw.line(low, C_SPFOREST_TREE, (tx, by), (bx, by - 4), 1)
        pygame.draw.line(
            low, C_SPFOREST_TREE, (bx, by - 4), (bx + side * 2, by - 7), 1
        )

    if rng is not None and rng.random() < 0.28:
        eye_y = min(base_y - 4, fork_y + rng.randint(1, 5))
        if 1 <= tx - 1 and tx + 1 < pw and 0 <= eye_y < ph:
            low.set_at((tx - 1, eye_y), C_SPFOREST_GLOW)
            low.set_at((tx + 1, eye_y), C_SPFOREST_GLOW)


def build_procedural_8bit_night_forest(
    scene_w: int, scene_h: int, ground_y: int, pixel_size: int = 4
) -> pygame.Surface:
    pw = max(240, scene_w // pixel_size)
    ph = max(90, scene_h // pixel_size)
    p_ground = max(20, int(round(ground_y / pixel_size)))

    low = pygame.Surface((pw, ph))
    rng = random.Random(717769)

    horizon_y = max(16, int(p_ground * 0.72))
    for y in range(horizon_y):
        t = y / max(1, horizon_y - 1)
        if t < 0.55:
            k = t / 0.55
            col = (
                int(
                    C_SPFOREST_SKY_TOP[0]
                    + (C_SPFOREST_SKY_MID[0] - C_SPFOREST_SKY_TOP[0]) * k
                ),
                int(
                    C_SPFOREST_SKY_TOP[1]
                    + (C_SPFOREST_SKY_MID[1] - C_SPFOREST_SKY_TOP[1]) * k
                ),
                int(
                    C_SPFOREST_SKY_TOP[2]
                    + (C_SPFOREST_SKY_MID[2] - C_SPFOREST_SKY_TOP[2]) * k
                ),
            )
        else:
            k = (t - 0.55) / 0.45
            col = (
                int(
                    C_SPFOREST_SKY_MID[0]
                    + (C_SPFOREST_SKY_HOR[0] - C_SPFOREST_SKY_MID[0]) * k
                ),
                int(
                    C_SPFOREST_SKY_MID[1]
                    + (C_SPFOREST_SKY_HOR[1] - C_SPFOREST_SKY_MID[1]) * k
                ),
                int(
                    C_SPFOREST_SKY_MID[2]
                    + (C_SPFOREST_SKY_HOR[2] - C_SPFOREST_SKY_MID[2]) * k
                ),
            )
        pygame.draw.line(low, col, (0, y), (pw, y))

    for _ in range(max(70, pw // 3)):
        sx = rng.randint(1, pw - 2)
        sy = rng.randint(1, max(4, horizon_y - 4))
        low.set_at(
            (sx, sy),
            C_STAR_WHITE if rng.random() < 0.8 else C_SPFOREST_MOON_CORE,
        )

    moon_x = max(22, int(pw * 0.16))
    moon_y = max(10, int(horizon_y * 0.30))
    moon_r = max(4, min(8, ph // 20))
    pygame.draw.circle(low, C_SPFOREST_MOON_GLOW, (moon_x, moon_y), moon_r + 3)
    pygame.draw.circle(low, C_SPFOREST_MOON_CORE, (moon_x, moon_y), moon_r)

    far_base = max(14, int(horizon_y * 0.78))
    for x in range(0, pw, 2):
        h_wave = math.sin(x * 0.045) * 4.0 + math.cos(x * 0.019) * 3.0
        hy = min(p_ground, int(far_base - h_wave))
        pygame.draw.rect(
            low, C_SPFOREST_HILL_FAR, (x, hy, 2, max(1, p_ground - hy))
        )

    mid_base = max(18, int(horizon_y * 0.92))
    for x in range(0, pw, 2):
        h_wave = math.cos(x * 0.036 + 0.7) * 3.5 + math.sin(x * 0.015) * 2.5
        hy = min(p_ground, int(mid_base - h_wave))
        pygame.draw.rect(
            low, C_SPFOREST_HILL_MID, (x, hy, 2, max(1, p_ground - hy))
        )

    tree_step = max(22, pw // 24)
    for idx, tx in enumerate(range(10, pw - 8, tree_step)):
        jx = tx + rng.randint(-4, 4)
        tree_h = rng.randint(14, max(18, int(p_ground * 0.56)))
        t_scale = 0.85 if idx % 3 == 0 else (1.15 if idx % 4 == 0 else 1.0)
        _draw_8bit_dead_tree(low, jx, p_ground, tree_h, scale=t_scale, rng=rng)

    for x in range(0, pw, 2):
        ridge = abs(math.sin(x * 0.042 + 0.4)) * 3.5
        ry = min(ph - 2, max(1, p_ground - int(ridge)))
        pygame.draw.rect(
            low, C_SPFOREST_HILL_NEAR, (x, ry, 2, max(2, ph - ry))
        )

    pygame.draw.rect(
        low, C_SPFOREST_GROUND_DARK, (0, p_ground, pw, max(2, ph - p_ground))
    )

    for _ in range(max(18, pw // 14)):
        gx = rng.randint(4, pw - 5)
        gy = rng.randint(max(6, p_ground - 12), min(ph - 2, p_ground + 6))
        low.set_at((gx, gy), C_SPFOREST_GLOW)

    return pygame.transform.scale(low, (scene_w, scene_h))