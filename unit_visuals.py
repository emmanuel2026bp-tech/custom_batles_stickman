import math
import pygame

# aqui van los disenos de unidades, no alterar ni borrar contenido en este modulo

ECLIPSO_FLIGHT_ALTITUDE_PX: float = 120.0
ECLIPSO_TEAM_B_BODY_COLOR: tuple[int, int, int] = (198, 44, 48)


def draw_python_shield(
    screen: pygame.Surface,
    cx: int,
    cy: int,
    facing: int,
    shield_w: int = 16,
    shield_h: int = 28,
    flash: bool = False,
) -> None:
    rect = pygame.Rect(
        cx - shield_w // 2,
        cy - shield_h // 2,
        shield_w,
        shield_h,
    )

    rim_col = (255, 255, 255) if flash else (196, 206, 222)
    bg_col = (255, 255, 255) if flash else (28, 32, 42)
    py_blue = (255, 255, 255) if flash else (55, 118, 171)
    py_yellow = (255, 255, 255) if flash else (255, 212, 59)
    eye_col = (255, 255, 255) if flash else (245, 248, 252)

    pygame.draw.rect(screen, bg_col, rect, border_radius=5)
    pygame.draw.rect(screen, rim_col, rect, width=2, border_radius=5)

    inner_w = max(8, shield_w - 4)
    inner_h = max(14, shield_h - 6)
    ix = cx - inner_w // 2
    iy = cy - inner_h // 2
    mid_y = iy + inner_h // 2

    top_rect = pygame.Rect(ix, iy, inner_w, inner_h // 2)
    pygame.draw.rect(screen, py_blue, top_rect, border_radius=3)
    pygame.draw.rect(
        screen,
        py_blue,
        (ix + inner_w // 2, iy + 1, inner_w // 2, max(3, inner_h // 4)),
        border_radius=2,
    )

    bot_rect = pygame.Rect(ix, mid_y, inner_w, inner_h - inner_h // 2)
    pygame.draw.rect(screen, py_yellow, bot_rect, border_radius=3)
    pygame.draw.rect(
        screen,
        py_yellow,
        (
            ix,
            bot_rect.bottom - max(4, inner_h // 4) - 1,
            inner_w // 2,
            max(3, inner_h // 4),
        ),
        border_radius=2,
    )

    pygame.draw.line(screen, bg_col, (ix + 1, mid_y), (ix + inner_w - 1, mid_y), 2)

    eye_blue_x = ix + max(2, inner_w // 4) + (facing * 1)
    eye_blue_y = iy + max(2, inner_h // 5)
    eye_yellow_x = ix + inner_w - max(3, inner_w // 4) + (facing * 1)
    eye_yellow_y = bot_rect.bottom - max(3, inner_h // 5)

    pygame.draw.circle(screen, eye_col, (eye_blue_x, eye_blue_y), 1)
    pygame.draw.circle(screen, eye_col, (eye_yellow_x, eye_yellow_y), 1)


def draw_shadowrath_visual(
    screen: pygame.Surface,
    *,
    sx: int,
    sy: int,
    facing: int,
    team_color: tuple[int, int, int],
    walk_phase: float,
    atk_timer: float,
    cooldown: float,
    flash: bool,
) -> None:
    body_col = (255, 255, 255) if flash else (24, 26, 34)
    outline_col = (245, 248, 255) if flash else (10, 12, 18)
    staff_col = (255, 255, 255) if flash else (138, 86, 42)
    blade_col = (255, 255, 255) if flash else (228, 236, 248)
    band_col = (255, 255, 255) if flash else team_color

    stride = math.sin(walk_phase) * 7.0
    bob = abs(math.cos(walk_phase)) * 2.0

    head_x = sx + facing * 1
    head_y = int(round(sy - 41 - bob))
    hip_x = sx
    hip_y = int(round(sy - 15 - bob * 0.5))
    shoulder_x = sx
    shoulder_y = int(round(sy - 31 - bob * 0.8))

    staff_ang = math.radians(-42 if facing == 1 else -138)
    staff_half = 28.0
    st_x1 = int(round(shoulder_x - math.cos(staff_ang) * staff_half))
    st_y1 = int(round(shoulder_y - math.sin(staff_ang) * staff_half))
    st_x2 = int(round(shoulder_x + math.cos(staff_ang) * staff_half))
    st_y2 = int(round(shoulder_y + math.sin(staff_ang) * staff_half))
    pygame.draw.line(screen, outline_col, (st_x1, st_y1), (st_x2, st_y2), 3)
    pygame.draw.line(screen, staff_col, (st_x1, st_y1), (st_x2, st_y2), 2)

    back_shoulder_x = shoulder_x - facing * 2
    back_shoulder_y = shoulder_y + 1
    grip_x = int(round(shoulder_x - math.cos(staff_ang) * 9.0))
    grip_y = int(round(shoulder_y - math.sin(staff_ang) * 9.0))
    pygame.draw.line(
        screen, outline_col, (back_shoulder_x, back_shoulder_y), (grip_x, grip_y), 4
    )
    pygame.draw.line(
        screen, body_col, (back_shoulder_x, back_shoulder_y), (grip_x, grip_y), 2
    )

    foot_l_x = int(round(hip_x - facing * (6 + stride)))
    foot_l_y = sy
    knee_l_x = int(round((hip_x + foot_l_x) * 0.5 - facing * 2))
    knee_l_y = int(round((hip_y + foot_l_y) * 0.5))

    foot_r_x = int(round(hip_x + facing * (7 - stride)))
    foot_r_y = sy
    knee_r_x = int(round((hip_x + foot_r_x) * 0.5 + facing * 3))
    knee_r_y = int(round((hip_y + foot_r_y) * 0.5 - 1))

    for kx, ky, fx, fy in (
        (knee_l_x, knee_l_y, foot_l_x, foot_l_y),
        (knee_r_x, knee_r_y, foot_r_x, foot_r_y),
    ):
        pygame.draw.line(screen, outline_col, (hip_x, hip_y), (kx, ky), 4)
        pygame.draw.line(screen, body_col, (hip_x, hip_y), (kx, ky), 2)
        pygame.draw.line(screen, outline_col, (kx, ky), (fx, fy), 4)
        pygame.draw.line(screen, body_col, (kx, ky), (fx, fy), 2)

    pygame.draw.line(
        screen, outline_col, (shoulder_x, shoulder_y), (hip_x, hip_y), 4
    )
    pygame.draw.line(
        screen, body_col, (shoulder_x, shoulder_y), (hip_x, hip_y), 2
    )

    pygame.draw.circle(screen, outline_col, (head_x, head_y), 7)
    pygame.draw.circle(screen, body_col, (head_x, head_y), 5)

    eye_x = head_x + facing * 2
    eye_y = head_y
    pygame.draw.line(
        screen,
        band_col,
        (head_x - facing * 5, head_y - 2),
        (head_x + facing * 5, head_y - 2),
        2,
    )
    pygame.draw.line(
        screen,
        (248, 252, 255),
        (eye_x - facing * 1, eye_y),
        (eye_x + facing * 2, eye_y),
        1,
    )

    knot_x = head_x - facing * 6
    knot_y = head_y - 2
    wave_1 = math.sin(walk_phase * 1.4 + 0.4) * 4.0
    wave_2 = math.cos(walk_phase * 1.4 + 1.3) * 5.0

    ribbon1_mid = (
        int(round(knot_x - facing * 11)),
        int(round(knot_y - 2 + wave_1 * 0.5)),
    )
    ribbon1_end = (
        int(round(knot_x - facing * 22)),
        int(round(knot_y + 1 + wave_1)),
    )
    ribbon2_mid = (
        int(round(knot_x - facing * 10)),
        int(round(knot_y + 3 + wave_2 * 0.5)),
    )
    ribbon2_end = (
        int(round(knot_x - facing * 20)),
        int(round(knot_y + 9 + wave_2)),
    )

    for p_mid, p_end in ((ribbon1_mid, ribbon1_end), (ribbon2_mid, ribbon2_end)):
        pygame.draw.line(screen, outline_col, (knot_x, knot_y), p_mid, 4)
        pygame.draw.line(screen, outline_col, p_mid, p_end, 4)
        pygame.draw.line(screen, band_col, (knot_x, knot_y), p_mid, 2)
        pygame.draw.line(screen, band_col, p_mid, p_end, 2)

    atk_ratio = 0.0
    if cooldown > 0.0 and atk_timer > 0.0:
        atk_ratio = max(0.0, min(1.0, atk_timer / cooldown))

    if atk_ratio > 0.65:
        swing_ang = math.radians(-75 if facing == 1 else -105)
    elif atk_ratio > 0.25:
        swing_ang = math.radians(28 if facing == 1 else 152)
    else:
        swing_ang = math.radians(-18 if facing == 1 else -162)

    hand_x = int(round(shoulder_x + math.cos(swing_ang) * 10.0))
    hand_y = int(round(shoulder_y + math.sin(swing_ang) * 10.0))
    pygame.draw.line(
        screen, outline_col, (shoulder_x, shoulder_y), (hand_x, hand_y), 4
    )
    pygame.draw.line(
        screen, body_col, (shoulder_x, shoulder_y), (hand_x, hand_y), 2
    )

    guard_x = int(round(hand_x + math.cos(swing_ang) * 3.0))
    guard_y = int(round(hand_y + math.sin(swing_ang) * 3.0))
    tip_x = int(round(guard_x + math.cos(swing_ang - facing * 0.14) * 19.0))
    tip_y = int(round(guard_y + math.sin(swing_ang - facing * 0.14) * 19.0))

    pygame.draw.line(screen, band_col, (hand_x, hand_y), (guard_x, guard_y), 2)
    pygame.draw.line(
        screen, outline_col, (guard_x, guard_y), (tip_x, tip_y), 3
    )
    pygame.draw.line(screen, blade_col, (guard_x, guard_y), (tip_x, tip_y), 2)


def draw_juggerknight_visual(
    screen: pygame.Surface,
    *,
    sx: int,
    sy: int,
    facing: int,
    team_color: tuple[int, int, int],
    walk_phase: float,
    atk_timer: float,
    cooldown: float,
    flash: bool,
) -> None:
    stick_col = (255, 255, 255) if flash else team_color
    armor_dark = (255, 255, 255) if flash else (30, 32, 42)
    armor_mid = (255, 255, 255) if flash else (62, 66, 82)
    visor_bg = (255, 255, 255) if flash else (12, 14, 20)
    eye_glint = (255, 255, 255) if flash else (248, 252, 255)
    edge_light = (255, 255, 255) if flash else (188, 194, 210)
    axe_black = (255, 255, 255) if flash else (16, 18, 24)
    axe_trim = (255, 255, 255) if flash else (58, 62, 76)

    stride = math.sin(walk_phase) * 7.5
    bob = abs(math.cos(walk_phase)) * 1.5
    swing = 1.0 if atk_timer > max(0.0, cooldown - 0.16) else 0.0

    # Cuerpo un poco más grande y robusto
    hip = (sx, int(round(sy - 16 - bob * 0.4)))
    shoulder = (sx, int(round(sy - 34 - bob * 0.7)))
    head_center = (sx + facing * 1, int(round(sy - 45 - bob)))

    foot_a = (sx + int(round(stride * facing)), sy)
    foot_b = (sx - int(round(stride * facing)), sy)
    pygame.draw.line(screen, armor_dark, hip, foot_a, 6)
    pygame.draw.line(screen, stick_col, hip, foot_a, 3)
    pygame.draw.line(screen, armor_dark, hip, foot_b, 6)
    pygame.draw.line(screen, stick_col, hip, foot_b, 3)

    # Torso y armadura oscura con placas y detalle del equipo
    pygame.draw.line(screen, armor_dark, hip, shoulder, 7)
    chest_rect = pygame.Rect(sx - 8, shoulder[1] - 1, 16, 17)
    pygame.draw.rect(screen, armor_dark, chest_rect, border_radius=3)
    pygame.draw.rect(screen, armor_mid, chest_rect.inflate(-4, -5), border_radius=2)
    pygame.draw.line(
        screen,
        stick_col,
        (chest_rect.left + 2, hip[1] - 2),
        (chest_rect.right - 2, hip[1] - 2),
        2,
    )
    pygame.draw.circle(
        screen,
        armor_mid,
        (shoulder[0] - facing * 6, shoulder[1] + 1),
        5,
    )

    # Hacha negra sostenida como un Sword (guardia en -0.5 rad, tajo en -1.15 rad)
    axe_ang = -1.15 if swing > 0.0 else -0.5
    hand_x = shoulder[0] + int(round(math.cos(axe_ang) * 11 * facing))
    hand_y = shoulder[1] + int(round(math.sin(axe_ang) * 11))
    pygame.draw.line(screen, armor_dark, shoulder, (hand_x, hand_y), 5)
    pygame.draw.line(screen, stick_col, shoulder, (hand_x, hand_y), 2)

    haft_x = hand_x + int(round(math.cos(axe_ang) * 12 * facing))
    haft_y = hand_y + int(round(math.sin(axe_ang) * 12))
    pygame.draw.line(screen, axe_black, (hand_x, hand_y), (haft_x, haft_y), 3)

    axe_head = [
        (haft_x - facing * 2, haft_y - 5),
        (haft_x + facing * 6, haft_y - 4),
        (haft_x + facing * 10, haft_y + 2),
        (haft_x + facing * 7, haft_y + 9),
        (haft_x, haft_y + 8),
        (haft_x - facing * 1, haft_y + 2),
    ]
    pygame.draw.polygon(screen, axe_black, axe_head)
    pygame.draw.lines(
        screen,
        edge_light,
        False,
        [
            (haft_x + facing * 6, haft_y - 4),
            (haft_x + facing * 10, haft_y + 2),
            (haft_x + facing * 7, haft_y + 9),
        ],
        2,
    )
    pygame.draw.line(
        screen,
        axe_trim,
        (haft_x + facing * 1, haft_y - 1),
        (haft_x + facing * 5, haft_y + 2),
        1,
    )

    # Casco cubriendo toda la cabeza + visor tipo ninja
    hx, hy = head_center
    pygame.draw.circle(screen, armor_dark, (hx, hy), 7)

    helm_poly = [
        (hx - facing * 8, hy + 5),
        (hx - facing * 7, hy - 6),
        (hx, hy - 10),
        (hx + facing * 8, hy - 6),
        (hx + facing * 8, hy + 5),
        (hx + facing * 2, hy + 6),
        (hx - facing * 4, hy + 6),
    ]
    pygame.draw.polygon(screen, armor_dark, helm_poly)
    pygame.draw.polygon(
        screen,
        armor_mid,
        [
            (hx - facing * 5, hy - 5),
            (hx + facing * 1, hy - 9),
            (hx + facing * 7, hy - 5),
            (hx + facing * 3, hy - 2),
        ],
    )
    pygame.draw.polygon(
        screen,
        armor_mid,
        [
            (hx - facing * 2, hy - 8),
            (hx - facing * 7, hy - 15),
            (hx - facing * 5, hy - 20),
            (hx - facing * 1, hy - 15),
            (hx + facing * 2, hy - 9),
        ],
    )
    pygame.draw.polygon(
        screen,
        armor_dark,
        [
            (hx - facing * 6, hy - 5),
            (hx - facing * 13, hy - 11),
            (hx - facing * 13, hy - 15),
            (hx - facing * 8, hy - 10),
        ],
    )

    visor_x1 = hx - facing * 2
    visor_x2 = hx + facing * 7
    visor_y = hy - 1
    pygame.draw.line(screen, visor_bg, (visor_x1, visor_y), (visor_x2, visor_y), 3)
    pygame.draw.line(
        screen,
        eye_glint,
        (hx + facing * 2, visor_y),
        (hx + facing * 5, visor_y),
        1,
    )

    # Escudo más arriba en medio/frente del cuerpo
    sh_cx = sx + facing * (6 + int(round(swing * 3)))
    sh_cy = sy - 24

    shield_poly = [
        (sh_cx - facing * 9, sh_cy - 9),
        (sh_cx + facing * 10, sh_cy - 9),
        (sh_cx + facing * 11, sh_cy + 3),
        (sh_cx + facing * 1, sh_cy + 14),
        (sh_cx - facing * 8, sh_cy + 5),
    ]
    pygame.draw.polygon(screen, armor_dark, shield_poly)

    for sx_off, sy_off, tip_dx, tip_dy in (
        (-5, -9, -8, -16),
        (0, -9, 0, -17),
        (5, -9, 7, -15),
    ):
        pygame.draw.polygon(
            screen,
            armor_mid,
            [
                (sh_cx + facing * (sx_off - 2), sh_cy + sy_off),
                (sh_cx + facing * tip_dx, sh_cy + tip_dy),
                (sh_cx + facing * (sx_off + 2), sh_cy + sy_off),
            ],
        )

    pygame.draw.polygon(
        screen,
        armor_mid,
        [
            (sh_cx - facing * 4, sh_cy - 5),
            (sh_cx + facing * 7, sh_cy - 5),
            (sh_cx + facing * 8, sh_cy + 2),
            (sh_cx + facing * 1, sh_cy + 9),
            (sh_cx - facing * 5, sh_cy + 3),
        ],
    )
    pygame.draw.lines(
        screen,
        edge_light,
        False,
        [
            (sh_cx - facing * 9, sh_cy - 9),
            (sh_cx + facing * 10, sh_cy - 9),
            (sh_cx + facing * 11, sh_cy + 3),
            (sh_cx + facing * 1, sh_cy + 14),
        ],
        2,
    )


def _draw_eclipsor_wing(
    screen: pygame.Surface,
    shoulder_x: float,
    shoulder_y: float,
    facing: float,
    flap_wave: float,
    fill_color: tuple[int, int, int],
    trim_color: tuple[int, int, int],
) -> None:
    """Dibuja un ala membranosa oscura que sube y baja en el eje vertical."""
    vertical_lift = flap_wave * 11.0
    tip_dip = flap_wave * 16.0
    mid_dip = flap_wave * 9.0

    raw_points = [
        (0.0, 2.0),
        (-10.0 * facing, -16.0 + vertical_lift * 0.8),
        (-24.0 * facing, -24.0 + vertical_lift),
        (-36.0 * facing, -17.0 + tip_dip * 0.7),
        (-30.0 * facing, -9.0 + tip_dip),
        (-21.0 * facing, -11.0 + mid_dip),
        (-14.0 * facing, -2.0 + mid_dip * 0.8),
        (-6.0 * facing, 5.0 + vertical_lift * 0.4),
    ]

    points = [
        (int(round(shoulder_x + px)), int(round(shoulder_y + py)))
        for px, py in raw_points
    ]

    if len(points) >= 3:
        pygame.draw.polygon(screen, fill_color, points)
        pygame.draw.polygon(screen, trim_color, points, 2)


def _draw_eclipsor_horns(
    screen: pygame.Surface,
    head_x: float,
    head_y: float,
    facing: float,
    horn_color: tuple[int, int, int],
    trim_color: tuple[int, int, int],
) -> None:
    """Dibuja cuernitos pequeños en forma de triángulo sobre la cabeza."""
    main_horn = [
        (head_x + facing * 0.5, head_y - 4.0),
        (head_x + facing * 3.5, head_y - 4.5),
        (head_x + facing * 4.5, head_y - 9.0),
    ]
    pts_main = [(int(round(px)), int(round(py))) for px, py in main_horn]
    pygame.draw.polygon(screen, horn_color, pts_main)
    pygame.draw.polygon(screen, trim_color, pts_main, 1)

    back_horn = [
        (head_x - facing * 2.5, head_y - 3.5),
        (head_x + facing * 0.2, head_y - 4.0),
        (head_x + facing * 0.8, head_y - 8.0),
    ]
    pts_back = [(int(round(px)), int(round(py))) for px, py in back_horn]
    pygame.draw.polygon(screen, horn_color, pts_back)
    pygame.draw.polygon(screen, trim_color, pts_back, 1)


def _draw_eclipsor_bow(
    screen: pygame.Surface,
    hand_x: float,
    hand_y: float,
    facing: float,
    bow_color: tuple[int, int, int],
    string_color: tuple[int, int, int],
) -> None:
    """Dibuja el arco conectado directamente a la mano sin separar el brazo."""
    bow_x = hand_x + facing * 2.0
    top_tip = (bow_x - facing * 2.0, hand_y - 14.0)
    mid_curve = (bow_x + facing * 7.0, hand_y)
    bot_tip = (bow_x - facing * 2.0, hand_y + 14.0)

    pygame.draw.lines(
        screen,
        bow_color,
        False,
        [
            (int(round(p[0])), int(round(p[1])))
            for p in (top_tip, mid_curve, bot_tip)
        ],
        3,
    )

    nock_point = (bow_x - facing * 2.0, hand_y)
    pygame.draw.lines(
        screen,
        string_color,
        False,
        [
            (int(round(top_tip[0])), int(round(top_tip[1]))),
            (int(round(nock_point[0])), int(round(nock_point[1]))),
            (int(round(bot_tip[0])), int(round(bot_tip[1]))),
        ],
        1,
    )

    arrow_tail = (hand_x - facing * 1.0, hand_y)
    arrow_tip = (bow_x + facing * 13.0, hand_y)
    pygame.draw.line(
        screen,
        bow_color,
        (int(round(arrow_tail[0])), int(round(arrow_tail[1]))),
        (int(round(arrow_tip[0])), int(round(arrow_tip[1]))),
        2,
    )


def draw_eclipsor_visual(
    screen: pygame.Surface,
    font_small: pygame.font.Font,
    *,
    sx: int,
    sy: int,
    facing: int,
    team: str = "A",
    team_color: tuple[int, int, int],
    hp: int,
    max_hp: int,
    walk_phase: float,
    atk_timer: float,
    cooldown: float,
    flash: bool,
) -> None:
    """Dibuja al Eclipsor volando, batiendo sus alas y apuntando con su arco."""
    _ = (atk_timer, cooldown)
    time_sec = pygame.time.get_ticks() * 0.001
    flight_altitude = ECLIPSO_FLIGHT_ALTITUDE_PX
    bob_offset = math.sin(time_sec * 4.5 + walk_phase) * 4.5
    base_y = float(sy) - flight_altitude + bob_offset

    flap_speed = 9.0
    flap_wave = math.sin(time_sec * flap_speed + walk_phase)

    if flash:
        body_dark = (255, 255, 255)
    elif team == "B":
        body_dark = ECLIPSO_TEAM_B_BODY_COLOR
    else:
        body_dark = (24, 26, 32)
    horn_col = (255, 255, 255) if flash else (46, 50, 62)
    wing_fill = (245, 245, 245) if flash else (76, 80, 92)
    wing_outline = (255, 255, 255) if flash else (34, 36, 44)
    bow_col = (255, 255, 255) if flash else (30, 32, 38)
    string_col = (210, 215, 225)
    hp_col = (255, 255, 255) if flash else team_color

    hip_x = float(sx)
    hip_y = base_y - 16.0
    shoulder_x = float(sx) + facing * 2.0
    shoulder_y = base_y - 30.0
    head_x = shoulder_x + facing * 1.5
    head_y = shoulder_y - 7.5

    _draw_eclipsor_wing(
        screen,
        shoulder_x - facing * 2.0,
        shoulder_y - 1.0,
        float(facing),
        math.sin(time_sec * flap_speed + walk_phase - 0.35),
        (56, 60, 72) if not flash else (235, 235, 235),
        wing_outline,
    )

    quiver_start = (
        int(round(shoulder_x - facing * 3.0)),
        int(round(shoulder_y - 2.0)),
    )
    quiver_end = (
        int(round(hip_x - facing * 9.0)),
        int(round(hip_y + 7.0)),
    )
    pygame.draw.line(screen, body_dark, quiver_start, quiver_end, 5)

    leg_swing = math.sin(time_sec * 5.0 + walk_phase) * 0.25
    back_knee = (
        hip_x - facing * (6.0 + leg_swing * 8.0),
        hip_y + 8.0,
    )
    back_foot = (
        back_knee[0] - facing * 5.0,
        back_knee[1] + 8.0,
    )
    front_knee = (
        hip_x + facing * (6.0 - leg_swing * 6.0),
        hip_y + 7.0,
    )
    front_foot = (
        front_knee[0] - facing * 3.0,
        front_knee[1] + 9.0,
    )

    pygame.draw.lines(
        screen,
        body_dark,
        False,
        [
            (int(round(hip_x)), int(round(hip_y))),
            (int(round(back_knee[0])), int(round(back_knee[1]))),
            (int(round(back_foot[0])), int(round(back_foot[1]))),
        ],
        4,
    )
    pygame.draw.lines(
        screen,
        body_dark,
        False,
        [
            (int(round(hip_x)), int(round(hip_y))),
            (int(round(front_knee[0])), int(round(front_knee[1]))),
            (int(round(front_foot[0])), int(round(front_foot[1]))),
        ],
        4,
    )

    pygame.draw.line(
        screen,
        body_dark,
        (int(round(shoulder_x)), int(round(shoulder_y))),
        (int(round(head_x)), int(round(head_y + 2.0))),
        4,
    )
    pygame.draw.line(
        screen,
        body_dark,
        (int(round(hip_x)), int(round(hip_y))),
        (int(round(shoulder_x)), int(round(shoulder_y))),
        5,
    )
    _draw_eclipsor_horns(
        screen,
        head_x,
        head_y,
        float(facing),
        horn_col,
        wing_outline,
    )
    pygame.draw.circle(
        screen,
        body_dark,
        (int(round(head_x)), int(round(head_y))),
        6,
    )

    _draw_eclipsor_wing(
        screen,
        shoulder_x,
        shoulder_y,
        float(facing),
        flap_wave,
        wing_fill,
        wing_outline,
    )

    hand_x = shoulder_x + facing * 14.0
    hand_y = shoulder_y + 2.0
    pygame.draw.line(
        screen,
        body_dark,
        (int(round(shoulder_x)), int(round(shoulder_y))),
        (int(round(hand_x)), int(round(hand_y))),
        4,
    )
    _draw_eclipsor_bow(
        screen,
        hand_x,
        hand_y,
        float(facing),
        bow_col,
        string_col,
    )

    bar_w = 26
    bar_h = 4
    bx = sx - bar_w // 2
    by = int(round(head_y - 16.0))
    pygame.draw.rect(
        screen, (20, 20, 24), (bx - 1, by - 1, bar_w + 2, bar_h + 2)
    )
    ratio = max(0.0, min(1.0, hp / max(1, max_hp)))
    pygame.draw.rect(
        screen, hp_col, (bx, by, int(round(bar_w * ratio)), bar_h)
    )

    hp_txt = str(max(0, hp))
    hp_surf = font_small.render(hp_txt, True, hp_col)
    hp_shadow = font_small.render(hp_txt, True, (16, 16, 20))
    tx = sx - hp_surf.get_width() // 2
    ty = by - hp_surf.get_height() - 2
    screen.blit(hp_shadow, (tx + 1, ty + 1))
    screen.blit(hp_surf, (tx, ty))


def draw_fighter_visual(
    screen: pygame.Surface,
    cam_x: float,
    font_small: pygame.font.Font,
    *,
    kind: str,
    team: str,
    team_color: tuple[int, int, int],
    x: float,
    ground_y: int,
    hp: int,
    max_hp: int,
    walk_phase: float,
    atk_timer: float,
    cooldown: float,
    hit_flash: float,
) -> None:
    sx = int(round(x - cam_x))
    sy = ground_y
    if sx < -70 or sx > screen.get_width() + 70:
        return

    facing = 1 if team == "A" else -1
    flash = hit_flash > 0.0

    body_col = (255, 255, 255) if flash else team_color
    steel_col = (255, 255, 255) if flash else (222, 230, 242)
    heavy_steel_col = (255, 255, 255) if flash else (188, 200, 218)
    armor_trim_col = (255, 255, 255) if flash else (112, 128, 152)
    wood_col = (255, 255, 255) if flash else (142, 88, 42)
    strap_col = (255, 255, 255) if flash else (98, 60, 28)
    hat_col = (255, 255, 255) if flash else (52, 126, 68)
    hat_band_col = (255, 255, 255) if flash else (36, 92, 48)
    feather_col = (255, 255, 255) if flash else (226, 72, 64)

    if kind == "ninja":
        draw_shadowrath_visual(
            screen,
            sx=sx,
            sy=sy,
            facing=facing,
            team_color=team_color,
            walk_phase=walk_phase,
            atk_timer=atk_timer,
            cooldown=cooldown,
            flash=flash,
        )
    elif kind == "juggerknight":
        draw_juggerknight_visual(
            screen,
            sx=sx,
            sy=sy,
            facing=facing,
            team_color=team_color,
            walk_phase=walk_phase,
            atk_timer=atk_timer,
            cooldown=cooldown,
            flash=flash,
        )
    elif kind == "eclipsor":
        draw_eclipsor_visual(
            screen,
            font_small,
            sx=sx,
            sy=sy,
            facing=facing,
            team=team,
            team_color=team_color,
            hp=hp,
            max_hp=max_hp,
            walk_phase=walk_phase,
            atk_timer=atk_timer,
            cooldown=cooldown,
            flash=flash,
        )
        return
    else:
        stride = math.sin(walk_phase) * 7.0
        swing = 1.0 if atk_timer > max(0.0, cooldown - 0.16) else 0.0

        hip = (sx, sy - 15)
        shoulder = (sx, sy - 31)
        head_center = (sx, sy - 41)

        if kind == "archidon":
            quiver_top = (sx - facing * 8, sy - 36)
            quiver_bot = (sx - facing * 4, sy - 19)
            pygame.draw.line(
                screen, strap_col, quiver_top, (sx + facing * 3, sy - 21), 2
            )
            pygame.draw.line(screen, wood_col, quiver_bot, quiver_top, 6)
            pygame.draw.line(
                screen,
                strap_col,
                (sx - facing * 7, sy - 27),
                (sx - facing * 5, sy - 27),
                2,
            )
            for idx_arr, off_x in enumerate((-3, -1, 1, 3)):
                ax0 = quiver_top[0] + off_x * facing
                ay0 = quiver_top[1] - (2 if idx_arr in (1, 2) else 0)
                pygame.draw.line(
                    screen,
                    steel_col,
                    (ax0, ay0),
                    (ax0 - facing * 2, ay0 - 7),
                    2,
                )

        foot_a = (sx + int(round(stride * facing)), sy)
        foot_b = (sx - int(round(stride * facing)), sy)
        pygame.draw.line(screen, body_col, hip, foot_a, 3)
        pygame.draw.line(screen, body_col, hip, foot_b, 3)
        pygame.draw.line(screen, body_col, hip, shoulder, 3)

        if kind == "sword":
            pygame.draw.line(screen, steel_col, (sx, sy - 29), (sx, sy - 19), 6)
            pygame.draw.line(
                screen, armor_trim_col, (sx - 2, sy - 24), (sx + 2, sy - 24), 2
            )
            pygame.draw.circle(screen, armor_trim_col, (sx, sy - 27), 1)
            pygame.draw.circle(screen, armor_trim_col, (sx, sy - 21), 1)
            pygame.draw.circle(
                screen, steel_col, (shoulder[0] - facing * 4, shoulder[1]), 4
            )
            pygame.draw.arc(
                screen,
                armor_trim_col,
                (shoulder[0] - facing * 4 - 4, shoulder[1] - 4, 8, 8),
                0.0,
                math.pi,
                1,
            )
        elif kind == "lanzatonio":
            chest_rect = pygame.Rect(sx - 6, sy - 31, 12, 14)
            pygame.draw.rect(screen, heavy_steel_col, chest_rect, border_radius=2)
            pygame.draw.rect(
                screen, armor_trim_col, chest_rect, width=1, border_radius=2
            )
            pygame.draw.line(
                screen, armor_trim_col, (sx - 4, sy - 24), (sx + 4, sy - 24), 2
            )
            for ry in (sy - 28, sy - 21):
                pygame.draw.circle(screen, steel_col, (sx - 3, ry), 1)
                pygame.draw.circle(screen, steel_col, (sx + 3, ry), 1)
            pygame.draw.circle(
                screen, heavy_steel_col, (shoulder[0] - facing * 5, shoulder[1]), 4
            )
            pygame.draw.circle(
                screen, steel_col, (shoulder[0] + facing * 4, shoulder[1] + 1), 3
            )

        pygame.draw.circle(screen, body_col, head_center, 6)

        if kind == "sword":
            hx, hy = head_center
            pygame.draw.arc(
                screen, steel_col, (hx - 7, hy - 8, 14, 10), 0.0, math.pi, 3
            )
            pygame.draw.arc(
                screen,
                armor_trim_col,
                (hx - 7, hy - 8, 14, 10),
                0.15,
                math.pi - 0.15,
                1,
            )
            pygame.draw.line(screen, steel_col, (hx - 7, hy - 3), (hx + 7, hy - 3), 2)
            pygame.draw.line(
                screen,
                armor_trim_col,
                (hx + facing * 2, hy - 3),
                (hx + facing * 6, hy - 3),
                2,
            )
            pygame.draw.line(
                screen, feather_col, (hx, hy - 8), (hx - facing * 5, hy - 14), 2
            )
            pygame.draw.circle(screen, steel_col, (hx, hy - 8), 2)
        elif kind == "lanzatonio":
            hx, hy = head_center
            pygame.draw.arc(
                screen,
                heavy_steel_col,
                (hx - 8, hy - 10, 16, 12),
                -0.15,
                math.pi + 0.15,
                4,
            )
            pygame.draw.arc(
                screen,
                armor_trim_col,
                (hx - 8, hy - 10, 16, 12),
                0.0,
                math.pi,
                1,
            )
            pygame.draw.line(
                screen, heavy_steel_col, (hx - 8, hy - 4), (hx + 8, hy - 4), 2
            )
            pygame.draw.line(
                screen,
                steel_col,
                (hx + facing * 6, hy - 4),
                (hx + facing * 6, hy + 2),
                2,
            )
            pygame.draw.line(
                screen,
                steel_col,
                (hx - facing * 1, hy - 10),
                (hx - facing * 8, hy - 16),
                3,
            )
            pygame.draw.line(
                screen,
                feather_col,
                (hx - facing * 6, hy - 14),
                (hx - facing * 11, hy - 18),
                2,
            )
        elif kind == "archidon":
            hx, hy = head_center
            pygame.draw.line(
                screen, hat_col, (hx - 12, hy - 5), (hx + 12, hy - 5), 2
            )
            pygame.draw.polygon(
                screen,
                hat_col,
                [
                    (hx - 7, hy - 5),
                    (hx, hy - 15),
                    (hx + 7, hy - 5),
                ],
            )
            pygame.draw.line(
                screen, hat_band_col, (hx - 6, hy - 6), (hx + 6, hy - 6), 2
            )
            pygame.draw.line(
                screen,
                feather_col,
                (hx - facing * 3, hy - 9),
                (hx - facing * 13, hy - 18),
                2,
            )

        if kind == "sword":
            ang = -1.15 if swing > 0.0 else -0.5
            hand_x = shoulder[0] + int(round(math.cos(ang) * 10 * facing))
            hand_y = shoulder[1] + int(round(math.sin(ang) * 10))
            pygame.draw.line(screen, body_col, shoulder, (hand_x, hand_y), 3)

            tip_x = hand_x + int(round(math.cos(ang) * 18 * facing))
            tip_y = hand_y + int(round(math.sin(ang) * 18))
            pygame.draw.line(screen, steel_col, (hand_x, hand_y), (tip_x, tip_y), 3)

        elif kind == "archidon":
            hand_x = shoulder[0] + facing * 9
            hand_y = shoulder[1] + 2
            pygame.draw.line(screen, body_col, shoulder, (hand_x, hand_y), 3)

            bow_x = hand_x + facing * 4
            start_a = -math.pi * 0.45 if facing == 1 else math.pi * 0.55
            end_a = math.pi * 0.45 if facing == 1 else math.pi * 1.45
            pygame.draw.arc(
                screen,
                wood_col,
                (bow_x - 5, hand_y - 11, 10, 22),
                start_a,
                end_a,
                3,
            )
            arrow_tip_x = bow_x + facing * (12 if swing == 0.0 else 20)
            pygame.draw.line(
                screen, wood_col, (hand_x, hand_y), (arrow_tip_x, hand_y), 2
            )

        elif kind == "lanzatonio":
            thrust = int(round(swing * 10 * facing))
            hand_x = shoulder[0] + facing * 8 + thrust
            hand_y = shoulder[1] + 3
            pygame.draw.line(screen, body_col, shoulder, (hand_x, hand_y), 3)

            tail_x = hand_x - facing * 16
            tip_x = hand_x + facing * 24
            pygame.draw.line(
                screen, wood_col, (tail_x, hand_y + 1), (tip_x, hand_y + 1), 3
            )
            pygame.draw.polygon(
                screen,
                steel_col,
                [
                    (tip_x, hand_y - 3),
                    (tip_x + facing * 7, hand_y + 1),
                    (tip_x, hand_y + 5),
                ],
            )

            shield_cx = sx + facing * (11 + int(round(swing * 4)))
            shield_cy = sy - 18
            draw_python_shield(
                screen,
                shield_cx,
                shield_cy,
                facing=facing,
                shield_w=16,
                shield_h=28,
                flash=flash,
            )

    bar_w = 26
    bar_h = 4
    bx = sx - bar_w // 2
    by = sy - 66
    pygame.draw.rect(
        screen, (20, 20, 24), (bx - 1, by - 1, bar_w + 2, bar_h + 2)
    )
    ratio = max(0.0, min(1.0, hp / max(1, max_hp)))
    pygame.draw.rect(
        screen, body_col, (bx, by, int(round(bar_w * ratio)), bar_h)
    )

    hp_txt = str(max(0, hp))
    hp_surf = font_small.render(hp_txt, True, body_col)
    hp_shadow = font_small.render(hp_txt, True, (16, 16, 20))
    tx = sx - hp_surf.get_width() // 2
    ty = sy - 80
    screen.blit(hp_shadow, (tx + 1, ty + 1))
    screen.blit(hp_surf, (tx, ty))