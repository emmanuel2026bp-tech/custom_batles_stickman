import math
import random
from typing import TYPE_CHECKING

import pygame

from game_config import TEAM_COLORS
from sound_effects import (
    play_arrow_impact_sound,
    play_bow_draw_sound,
    play_shield_block_sound,
    play_shuriken_impact_sound,
)

if TYPE_CHECKING:
    from fighter import Fighter

ECLIPSO_FLIGHT_ALTITUDE_PX: float = 120.0


class ChargeTrail:
    def __init__(
        self,
        x: float,
        y: float,
        direction: float,
        color: tuple[int, int, int],
        accent_color: tuple[int, int, int] = (255, 195, 65),
    ):
        self.x = x
        self.y = y
        self.direction = 1.0 if direction >= 0.0 else -1.0
        self.color = color
        self.accent_color = accent_color
        self.age = 0.0
        self.max_age = 0.22
        self.active = True

    def update(self, dt: float) -> bool:
        if not self.active:
            return False
        self.age += dt
        if self.age >= self.max_age:
            self.active = False
            return False
        return True

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        if not self.active:
            return
        sx = int(round(self.x - cam_x))
        sy = int(round(self.y))
        if sx < -50 or sx > screen.get_width() + 50:
            return

        life_ratio = max(0.0, 1.0 - (self.age / self.max_age))
        streak_len = max(6.0, 24.0 * life_ratio)
        back_x = sx - int(round(self.direction * streak_len))
        width = max(2, int(round(4.5 * life_ratio)))

        for offset_y, col in (
            (-26, self.accent_color),
            (-16, self.color),
            (-8, self.accent_color),
        ):
            y_pos = sy + offset_y
            pygame.draw.line(
                screen,
                col,
                (back_x, y_pos + 2),
                (sx, y_pos - 2),
                width,
            )


class ImpactDust:
    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        radius: float,
        color: tuple[int, int, int] = (210, 196, 170),
    ):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
        self.color = color
        self.age = 0.0
        self.max_age = random.uniform(0.24, 0.40)
        self.active = True

    def update(self, dt: float, ground_y: int) -> bool:
        if not self.active:
            return False
        self.age += dt
        if self.age >= self.max_age:
            self.active = False
            return False
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.88
        self.vy = min(0.0, self.vy * 0.90)
        if self.y > ground_y:
            self.y = float(ground_y)
        return True

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        if not self.active:
            return
        sx = int(round(self.x - cam_x))
        sy = int(round(self.y))
        if sx < -30 or sx > screen.get_width() + 30:
            return
        life_ratio = max(0.0, 1.0 - (self.age / self.max_age))
        rad = max(2, int(round(self.radius * (0.55 + 0.65 * life_ratio))))
        pygame.draw.circle(screen, self.color, (sx, sy), rad)


class LooseEarthParticle:
    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        size: int,
        color: tuple[int, int, int] = (126, 86, 48),
        outline_color: tuple[int, int, int] = (68, 44, 24),
        max_age: float | None = None,
    ):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.size = max(2, int(size))
        self.color = color
        self.outline_color = outline_color
        self.age = 0.0
        self.max_age = (
            max_age if max_age is not None else random.uniform(0.38, 0.68)
        )
        self.angle = random.uniform(0.0, math.tau)
        self.ang_vel = random.uniform(-11.0, 11.0)
        self.settled = False
        self.active = True

    def update(self, dt: float, ground_y: int) -> bool:
        if not self.active or dt <= 0.0:
            return self.active
        self.age += dt
        if self.age >= self.max_age:
            self.active = False
            return False

        if not self.settled:
            self.vy += 640.0 * dt
            self.x += self.vx * dt
            self.y += self.vy * dt
            self.angle += self.ang_vel * dt

            if self.y >= ground_y:
                self.y = float(ground_y)
                self.vx *= 0.42
                self.ang_vel *= 0.45
                if abs(self.vy) > 90.0:
                    self.vy = -abs(self.vy) * 0.25
                else:
                    self.vx = 0.0
                    self.vy = 0.0
                    self.ang_vel = 0.0
                    self.settled = True
        return True

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        if not self.active:
            return
        sx = int(round(self.x - cam_x))
        sy = int(round(self.y))
        if sx < -30 or sx > screen.get_width() + 30:
            return

        life_ratio = max(0.0, 1.0 - (self.age / self.max_age))
        fade_scale = 0.55 + 0.45 * min(1.0, life_ratio * 1.4)
        rad = max(2, int(round(self.size * fade_scale)))

        pts: list[tuple[int, int]] = []
        for idx in range(5):
            ang = self.angle + idx * (math.tau / 5.0)
            r_mod = rad * (0.78 if idx % 2 == 1 else 1.0)
            px = sx + math.cos(ang) * r_mod
            py = sy - rad * 0.4 + math.sin(ang) * r_mod * 0.85
            pts.append((int(round(px)), int(round(py))))

        if len(pts) >= 3:
            pygame.draw.polygon(screen, self.color, pts)
            pygame.draw.polygon(screen, self.outline_color, pts, 1)


class GiantSlamEffect:
    def __init__(
        self,
        x: float,
        ground_y: float,
        direction: float = 1.0,
        max_radius: float = 78.0,
        accent_color: tuple[int, int, int] = (255, 185, 45),
        earth_color: tuple[int, int, int] = (122, 84, 46),
        duration: float = 0.36,
    ):
        self.x = x
        self.ground_y = float(ground_y)
        self.direction = 1.0 if direction >= 0.0 else -1.0
        self.max_radius = max(24.0, float(max_radius))
        self.accent_color = accent_color
        self.earth_color = earth_color
        self.age = 0.0
        self.max_age = max(0.10, float(duration))
        self.active = True

    def update(self, dt: float) -> bool:
        if not self.active or dt <= 0.0:
            return self.active
        self.age += dt
        if self.age >= self.max_age:
            self.active = False
            return False
        return True

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        if not self.active:
            return
        sx = int(round(self.x - cam_x))
        sy = int(round(self.ground_y))
        margin = int(self.max_radius) + 32
        if sx < -margin or sx > screen.get_width() + margin:
            return

        progress = max(0.0, min(1.0, self.age / self.max_age))
        fade = 1.0 - progress
        ease_out = 1.0 - ((1.0 - progress) ** 2.4)

        cur_rx = max(8.0, self.max_radius * ease_out)
        cur_ry = max(4.0, cur_rx * 0.24)

        surf_w = int(math.ceil(self.max_radius * 2.0 + 36.0))
        surf_h = int(math.ceil(self.max_radius * 0.8 + 36.0))
        cx = surf_w // 2
        cy = int(round(surf_h * 0.65))

        fx_surf = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)

        fill_alpha = max(0, min(255, int(round(95 * fade))))
        if fill_alpha > 0 and cur_rx >= 4.0 and cur_ry >= 2.0:
            fill_rect = pygame.Rect(
                int(round(cx - cur_rx)),
                int(round(cy - cur_ry)),
                int(round(cur_rx * 2.0)),
                int(round(cur_ry * 2.0)),
            )
            pygame.draw.ellipse(
                fx_surf,
                (*self.earth_color, fill_alpha),
                fill_rect,
            )

        ring_alpha = max(0, min(255, int(round(230 * fade))))
        ring_w = max(2, int(round(5.0 * fade + 1.0)))
        if ring_alpha > 0 and cur_rx >= 4.0 and cur_ry >= 2.0:
            ring_rect = pygame.Rect(
                int(round(cx - cur_rx)),
                int(round(cy - cur_ry)),
                int(round(cur_rx * 2.0)),
                int(round(cur_ry * 2.0)),
            )
            pygame.draw.ellipse(
                fx_surf,
                (*self.accent_color, ring_alpha),
                ring_rect,
                width=ring_w,
            )

        wave_alpha = max(0, min(255, int(round(210 * fade))))
        if wave_alpha > 0:
            for side in (-1.0, 1.0):
                tip_x = cx + side * cur_rx
                bias_lift = 1.25 if side == self.direction else 0.85
                arch_peak_x = cx + side * (cur_rx * 0.68)
                arch_peak_y = cy - max(5.0, cur_ry * 2.4 * fade * bias_lift)
                pts = [
                    (cx + int(round(side * cur_rx * 0.25)), cy),
                    (int(round(arch_peak_x)), int(round(arch_peak_y))),
                    (int(round(tip_x)), cy + 1),
                ]
                pygame.draw.lines(
                    fx_surf,
                    (*self.accent_color, wave_alpha),
                    False,
                    pts,
                    max(2, int(round(3.0 * fade + 1.0))),
                )

        screen.blit(fx_surf, (sx - cx, sy - cy))


def spawn_giant_slam_effects(
    impact_x: float,
    ground_y: int,
    direction: float,
    aoe_radius: float,
    earth_particles: list[LooseEarthParticle] | None,
    dust_particles: list[ImpactDust] | None,
    slam_effects: list[GiantSlamEffect] | None,
    rng: random.Random,
    accent_color: tuple[int, int, int] = (255, 185, 45),
) -> None:
    dir_sign = 1.0 if direction >= 0.0 else -1.0
    base_y = float(ground_y)
    spread_r = max(24.0, float(aoe_radius) * 0.75)

    if slam_effects is not None:
        slam_effects.append(
            GiantSlamEffect(
                impact_x,
                base_y,
                direction=dir_sign,
                max_radius=max(32.0, float(aoe_radius)),
                accent_color=accent_color,
            )
        )
        if len(slam_effects) > 120:
            del slam_effects[: len(slam_effects) - 120]

    earth_palette: tuple[tuple[int, int, int], ...] = (
        (134, 92, 50),
        (110, 74, 38),
        (152, 112, 68),
        (88, 58, 30),
    )

    if earth_particles is not None:
        for _ in range(18):
            offset_x = rng.uniform(-spread_r * 0.65, spread_r * 0.65)
            px = impact_x + offset_x
            out_dir = 1.0 if offset_x >= 0.0 else -1.0
            if rng.random() < 0.35:
                out_dir = dir_sign
            vx = out_dir * rng.uniform(45.0, 175.0) + rng.uniform(-30.0, 30.0)
            vy = -rng.uniform(95.0, 235.0)
            earth_particles.append(
                LooseEarthParticle(
                    px,
                    base_y - rng.uniform(0.0, 4.0),
                    vx,
                    vy,
                    size=rng.randint(2, 5),
                    color=rng.choice(earth_palette),
                )
            )
        if len(earth_particles) > 500:
            del earth_particles[: len(earth_particles) - 500]

    if dust_particles is not None:
        for _ in range(10):
            vx = dir_sign * rng.uniform(40.0, 145.0) + rng.uniform(-45.0, 45.0)
            vy = -rng.uniform(25.0, 85.0)
            dust_particles.append(
                ImpactDust(
                    impact_x + rng.uniform(-spread_r * 0.5, spread_r * 0.5),
                    base_y - rng.uniform(0.0, 4.0),
                    vx,
                    vy,
                    radius=rng.uniform(3.0, 6.5),
                    color=(196, 176, 144),
                )
            )
        if len(dust_particles) > 300:
            del dust_particles[: len(dust_particles) - 300]


class SplatterParticle:
    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        radius: int,
        color: tuple[int, int, int],
    ):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
        self.color = color
        self.age = 0.0
        self.max_age = random.uniform(0.45, 0.85)
        self.active = True

    def update(
        self,
        dt: float,
        ground_y: int,
        stains: list["BloodPuddle"] | None = None,
    ) -> bool:
        if not self.active:
            return False
        self.age += dt
        if self.age >= self.max_age:
            self.active = False
            return False
        self.vy += 680.0 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.y >= ground_y:
            self.y = float(ground_y)
            if stains is not None and random.random() < 0.35:
                stains.append(
                    BloodPuddle(
                        self.x,
                        ground_y + random.randint(1, 4),
                        max(4, self.radius + 2),
                        2,
                        self.color,
                    )
                )
                if len(stains) > 1600:
                    del stains[: len(stains) - 1600]
            self.vx *= 0.45
            self.vy = -abs(self.vy) * 0.25
            if abs(self.vy) < 25.0:
                self.active = False
                return False
        return True

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        if not self.active:
            return
        sx = int(round(self.x - cam_x))
        sy = int(round(self.y))
        if sx < -20 or sx > screen.get_width() + 20:
            return
        pygame.draw.circle(screen, self.color, (sx, sy), self.radius)


class BloodPuddle:
    def __init__(
        self,
        x: float,
        y: float,
        rx: int,
        ry: int,
        color: tuple[int, int, int],
    ):
        self.x = x
        self.y = y
        self.rx = rx
        self.ry = ry
        self.color = color

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        sx = int(round(self.x - cam_x))
        sy = int(round(self.y))
        if sx + self.rx < -20 or sx - self.rx > screen.get_width() + 20:
            return
        rect = pygame.Rect(sx - self.rx, sy - self.ry, self.rx * 2, self.ry * 2)
        pygame.draw.ellipse(screen, self.color, rect)


class LimbPiece:
    def __init__(
        self,
        kind: str,
        x: float,
        y: float,
        vx: float,
        vy: float,
        angle: float,
        ang_vel: float,
        length: float,
        thickness: int,
        color: tuple[int, int, int],
        trim_color: tuple[int, int, int] = (112, 128, 152),
    ):
        self.kind = kind
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.angle = angle
        self.ang_vel = ang_vel
        self.length = length
        self.thickness = thickness
        self.color = color
        self.trim_color = trim_color
        self.settled = False
        self.age = 0.0

    def update(
        self,
        dt: float,
        ground_y: int,
        world_w: int | None = None,
    ) -> bool:
        self.age += dt
        if self.settled:
            return True
        self.vy += 640.0 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.angle += self.ang_vel * dt

        if world_w is not None:
            min_x = 60.0
            max_x = float(world_w - 60)
            if self.x < min_x:
                self.x = min_x
                self.vx = abs(self.vx) * 0.45
            elif self.x > max_x:
                self.x = max_x
                self.vx = -abs(self.vx) * 0.45

        if self.y >= ground_y:
            self.y = float(ground_y)
            self.vx *= 0.42
            self.ang_vel *= 0.45
            if abs(self.vy) > 85.0:
                self.vy = -abs(self.vy) * 0.28
            else:
                self.vy = 0.0
                self.vx = 0.0
                self.ang_vel = 0.0
                self.settled = True
        return True

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        sx = int(round(self.x - cam_x))
        sy = int(round(self.y))
        if sx < -40 or sx > screen.get_width() + 40:
            return

        if self.kind == "head":
            rad = max(3, int(round(self.length)))
            pygame.draw.circle(screen, self.color, (sx, sy - rad), rad)
            return

        if self.kind == "helmet":
            rad = max(5, int(round(self.length * 0.5)))
            pygame.draw.arc(
                screen,
                self.color,
                (sx - rad, sy - rad - 2, rad * 2, rad + 3),
                0.0,
                math.pi,
                max(2, self.thickness),
            )
            pygame.draw.line(
                screen, self.trim_color, (sx - rad, sy - 1), (sx + rad, sy - 1), 2
            )
            return

        if self.kind == "hat":
            half_w = max(8, int(round(self.length * 0.55)))
            h = max(6, int(round(self.thickness * 2.2)))
            pygame.draw.line(
                screen, self.color, (sx - half_w, sy - 2), (sx + half_w, sy - 2), 2
            )
            pygame.draw.polygon(
                screen,
                self.color,
                [
                    (sx - half_w + 4, sy - 2),
                    (sx, sy - 2 - h),
                    (sx + half_w - 4, sy - 2),
                ],
            )
            pygame.draw.line(
                screen,
                self.trim_color,
                (sx - half_w + 5, sy - 3),
                (sx + half_w - 5, sy - 3),
                2,
            )
            return

        if self.kind == "armor":
            w = max(8, int(round(self.length)))
            h = max(7, int(round(self.thickness * 1.8)))
            rect = pygame.Rect(sx - w // 2, sy - h, w, h)
            pygame.draw.rect(screen, self.color, rect, border_radius=2)
            pygame.draw.rect(
                screen, self.trim_color, rect, width=1, border_radius=2
            )
            return

        if self.kind == "shield":
            w = max(10, int(round(self.length)))
            h = max(14, int(round(self.thickness * 1.6)))
            rect = pygame.Rect(sx - w // 2, sy - h, w, h)
            pygame.draw.rect(screen, (24, 26, 34), rect, border_radius=4)
            pygame.draw.rect(
                screen, self.trim_color, rect, width=2, border_radius=4
            )
            inner = pygame.Rect(sx - w // 2 + 3, sy - h + 3, w - 6, h - 6)
            pygame.draw.rect(screen, self.color, inner, border_radius=2)
            pygame.draw.line(
                screen,
                self.trim_color,
                (sx, sy - h + 3),
                (sx, sy - 3),
                2,
            )
            return

        if self.kind == "quiver":
            w = max(5, int(round(self.length)))
            h = max(10, int(round(self.thickness * 2.0)))
            rect = pygame.Rect(sx - w // 2, sy - h, w, h)
            pygame.draw.rect(screen, self.color, rect, border_radius=2)
            pygame.draw.line(
                screen, self.trim_color, (sx, sy - h), (sx, sy - h - 6), 2
            )
            return

        if self.kind == "axe":
            half = self.length * 0.5
            x1 = sx - math.cos(self.angle) * half
            y1 = sy - math.sin(self.angle) * half
            x2 = sx + math.cos(self.angle) * half
            y2 = sy + math.sin(self.angle) * half
            pygame.draw.line(
                screen,
                self.color,
                (int(round(x1)), int(round(y1))),
                (int(round(x2)), int(round(y2))),
                max(2, self.thickness),
            )
            tip_x = int(round(x2))
            tip_y = int(round(y2))
            perp_x = -math.sin(self.angle) * 6.0
            perp_y = math.cos(self.angle) * 6.0
            blade_x = int(round(x2 + math.cos(self.angle) * 7.0))
            blade_y = int(round(y2 + math.sin(self.angle) * 7.0))
            pts = [
                (tip_x, tip_y),
                (tip_x + int(round(perp_x)), tip_y + int(round(perp_y))),
                (
                    blade_x + int(round(perp_x * 0.6)),
                    blade_y + int(round(perp_y * 0.6)),
                ),
                (
                    blade_x - int(round(perp_x * 0.6)),
                    blade_y - int(round(perp_y * 0.6)),
                ),
                (tip_x - int(round(perp_x)), tip_y - int(round(perp_y))),
            ]
            pygame.draw.polygon(screen, self.trim_color, pts)
            return

        half = self.length * 0.5
        x1 = sx - math.cos(self.angle) * half
        y1 = sy - math.sin(self.angle) * half
        x2 = sx + math.cos(self.angle) * half
        y2 = sy + math.sin(self.angle) * half
        pygame.draw.line(
            screen,
            self.color,
            (int(round(x1)), int(round(y1))),
            (int(round(x2)), int(round(y2))),
            max(2, self.thickness),
        )
        if self.kind == "spear_tip":
            tip_x = int(round(x2))
            tip_y = int(round(y2))
            perp_x = -math.sin(self.angle) * 4.0
            perp_y = math.cos(self.angle) * 4.0
            head_x = int(round(x2 + math.cos(self.angle) * 7.0))
            head_y = int(round(y2 + math.sin(self.angle) * 7.0))
            pygame.draw.polygon(
                screen,
                (222, 230, 242),
                [
                    (tip_x + int(round(perp_x)), tip_y + int(round(perp_y))),
                    (head_x, head_y),
                    (tip_x - int(round(perp_x)), tip_y - int(round(perp_y))),
                ],
            )


def _segment_intersects_box(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    min_x: float,
    max_x: float,
    min_y: float,
    max_y: float,
) -> bool:
    """Devuelve True si el segmento (x1, y1)->(x2, y2) intersecta el rectángulo."""
    if min_x <= x1 <= max_x and min_y <= y1 <= max_y:
        return True
    if min_x <= x2 <= max_x and min_y <= y2 <= max_y:
        return True

    dx = x2 - x1
    dy = y2 - y1
    t0 = 0.0
    t1 = 1.0

    for p, q in (
        (-dx, x1 - min_x),
        (dx, max_x - x1),
        (-dy, y1 - min_y),
        (dy, max_y - y1),
    ):
        if abs(p) < 1e-9:
            if q < 0.0:
                return False
        else:
            r = q / p
            if p < 0.0:
                if r > t1:
                    return False
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return False
                if r < t1:
                    t1 = r
    return t0 <= t1


class ArrowProjectile:
    def __init__(
        self,
        x: float,
        y: float,
        target_x: float,
        target_y: float,
        damage: int,
        team: str,
        intended_target: "Fighter | None" = None,
    ):
        self.x = x
        self.y = y
        self.damage = damage
        self.team = team
        self.intended_target = intended_target
        self.active = True

        play_bow_draw_sound()

        dx = target_x - x
        dy = target_y - y
        flight_time = max(0.22, min(0.85, abs(dx) / 560.0))
        gravity = 520.0
        self.vx = dx / flight_time
        self.vy = (dy - 0.5 * gravity * flight_time * flight_time) / flight_time
        self.gravity = gravity

    @staticmethod
    def _enemy_hitbox(enemy: "Fighter") -> tuple[float, float, float, float]:
        kind = getattr(enemy, "kind", "")
        is_flying = getattr(enemy, "is_flying", False) or kind == "eclipsor"
        flight_lift = ECLIPSO_FLIGHT_ALTITUDE_PX if is_flying else 0.0

        raw_scale = getattr(enemy, "visual_scale", None)
        if raw_scale is None:
            raw_scale = getattr(enemy, "scale", 1.0)
        try:
            scale_val = max(1.0, float(raw_scale))
        except (TypeError, ValueError):
            scale_val = 1.0

        if kind == "giant":
            height_scale = max(scale_val, 1.55)
            body_height = max(56.0, 49.0 * height_scale)
            half_width = max(22.0, 14.0 * height_scale)
        else:
            body_height = max(48.0, 48.0 * scale_val)
            half_width = max(15.0, 15.0 * scale_val)

        min_x = enemy.x - half_width
        max_x = enemy.x + half_width
        min_y = enemy.ground_y - flight_lift - body_height
        max_y = enemy.ground_y - flight_lift + 5.0
        return min_x, max_x, min_y, max_y

    def update(
        self,
        dt: float,
        enemies: list["Fighter"],
        particles: list[SplatterParticle],
        stains: list[BloodPuddle],
        pieces: list[LimbPiece],
        popups: list["DamagePopup"],
        rng: random.Random,
        ground_y: int,
    ) -> None:
        if not self.active or dt <= 0.0:
            return
        prev_x = self.x
        prev_y = self.y
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt

        if self.y >= ground_y + 2:
            self.active = False
            return

        for enemy in enemies:
            if not enemy.alive:
                continue
            is_flying = getattr(enemy, "is_flying", False) or getattr(
                enemy, "kind", ""
            ) == "eclipsor"
            flight_lift = ECLIPSO_FLIGHT_ALTITUDE_PX if is_flying else 0.0
            min_x, max_x, min_y, max_y = self._enemy_hitbox(enemy)

            if _segment_intersects_box(
                prev_x, prev_y, self.x, self.y, min_x, max_x, min_y, max_y
            ):
                blocked_global = (
                    hasattr(enemy, "try_global_block")
                    and enemy.try_global_block("archidon", rng)
                )
                if blocked_global or enemy.try_block_arrow_from_kind(
                    "archidon", rng
                ):
                    play_shield_block_sound()
                    self.active = False
                    enemy.hit_flash = 0.08
                    popups.append(
                        DamagePopup(
                            enemy.x + rng.uniform(-5.0, 5.0),
                            float(enemy.ground_y - flight_lift - 46.0),
                            "BLOQUEO!",
                            (165, 210, 255),
                            vx=rng.uniform(-24.0, 24.0),
                            vy=-rng.uniform(75.0, 105.0),
                        )
                    )
                    return

                if hasattr(enemy, "try_ninja_dodge") and enemy.try_ninja_dodge(rng):
                    self.active = False
                    popups.append(
                        DamagePopup(
                            enemy.x + rng.uniform(-5.0, 5.0),
                            float(enemy.ground_y - flight_lift - 46.0),
                            "ESQUIVE!",
                            (140, 235, 255),
                            vx=rng.uniform(-24.0, 24.0),
                            vy=-rng.uniform(75.0, 105.0),
                        )
                    )
                    return

                play_arrow_impact_sound()
                dmg_taken = min(enemy.hp, self.damage)
                enemy.hp = max(0, enemy.hp - self.damage)
                enemy.hit_flash = 0.14
                popups.append(
                    DamagePopup(
                        enemy.x + rng.uniform(-6.0, 6.0),
                        float(enemy.ground_y - flight_lift - 44.0),
                        f"-{dmg_taken}",
                        enemy.team_color,
                        vx=rng.uniform(-36.0, 36.0),
                        vy=-rng.uniform(80.0, 125.0),
                    )
                )
                died = not enemy.alive
                if died and hasattr(enemy, "notify_death_sound"):
                    enemy.notify_death_sound()
                enemy.spawn_splatter(particles, stains, rng, heavy=died)
                if died and not enemy.death_splattered:
                    enemy.death_splattered = True
                    enemy.spawn_dismantle_pieces(pieces, rng)
                self.active = False
                return

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        if not self.active:
            return
        sx = int(round(self.x - cam_x))
        sy = int(round(self.y))
        if sx < -30 or sx > screen.get_width() + 30:
            return
        ang = math.atan2(self.vy, self.vx)
        tail_x = int(round(sx - math.cos(ang) * 14.0))
        tail_y = int(round(sy - math.sin(ang) * 14.0))
        pygame.draw.line(screen, (150, 96, 46), (tail_x, tail_y), (sx, sy), 2)
        pygame.draw.circle(screen, (224, 232, 244), (sx, sy), 2)


class ShurikenProjectile:
    def __init__(
        self,
        x: float,
        y: float,
        target_x: float,
        target_y: float,
        damage: int,
        team: str,
        is_crit: bool = False,
        intended_target: "Fighter | None" = None,
    ):
        self.x = x
        self.y = y
        self.damage = damage
        self.team = team
        self.is_crit = is_crit
        self.intended_target = intended_target
        self.active = True
        self.spin = 0.0

        dx = target_x - x
        dy = target_y - y
        dist = max(1.0, math.hypot(dx, dy))
        speed = 460.0
        self.vx = (dx / dist) * speed
        self.vy = (dy / dist) * speed
        self.max_travel = min(290.0, dist + 45.0)
        self.traveled = 0.0

    def update(
        self,
        dt: float,
        enemies: list["Fighter"],
        particles: list[SplatterParticle],
        stains: list[BloodPuddle],
        pieces: list[LimbPiece],
        popups: list["DamagePopup"],
        rng: random.Random,
        ground_y: int,
    ) -> None:
        if not self.active:
            return
        step_x = self.vx * dt
        step_y = self.vy * dt
        self.x += step_x
        self.y += step_y
        self.traveled += math.hypot(step_x, step_y)
        self.spin += 26.0 * dt

        if self.traveled >= self.max_travel or self.y >= ground_y + 4:
            self.active = False
            return

        for enemy in enemies:
            if not enemy.alive:
                continue
            is_flying = getattr(enemy, "is_flying", False) or getattr(
                enemy, "kind", ""
            ) == "eclipsor"
            flight_lift = ECLIPSO_FLIGHT_ALTITUDE_PX if is_flying else 0.0
            top_y = enemy.ground_y - flight_lift - 48.0
            bot_y = enemy.ground_y - flight_lift + 6.0

            if abs(enemy.x - self.x) <= 16.0 and top_y <= self.y <= bot_y:
                if hasattr(enemy, "try_global_block") and enemy.try_global_block(
                    "ninja", rng
                ):
                    play_shield_block_sound()
                    self.active = False
                    enemy.hit_flash = 0.08
                    popups.append(
                        DamagePopup(
                            enemy.x + rng.uniform(-5.0, 5.0),
                            float(enemy.ground_y - flight_lift - 46.0),
                            "BLOQUEO!",
                            (165, 210, 255),
                            vx=rng.uniform(-24.0, 24.0),
                            vy=-rng.uniform(75.0, 105.0),
                        )
                    )
                    return

                if hasattr(enemy, "try_ninja_dodge") and enemy.try_ninja_dodge(rng):
                    self.active = False
                    popups.append(
                        DamagePopup(
                            enemy.x + rng.uniform(-5.0, 5.0),
                            float(enemy.ground_y - flight_lift - 46.0),
                            "ESQUIVE!",
                            (140, 235, 255),
                            vx=rng.uniform(-24.0, 24.0),
                            vy=-rng.uniform(75.0, 105.0),
                        )
                    )
                    return

                play_shuriken_impact_sound()
                dmg_taken = min(enemy.hp, self.damage)
                enemy.hp = max(0, enemy.hp - self.damage)
                enemy.hit_flash = 0.14
                popup_col = (255, 132, 20) if self.is_crit else enemy.team_color
                popups.append(
                    DamagePopup(
                        enemy.x + rng.uniform(-6.0, 6.0),
                        float(enemy.ground_y - flight_lift - 44.0),
                        f"-{dmg_taken}",
                        popup_col,
                        vx=rng.uniform(-36.0, 36.0),
                        vy=-rng.uniform(80.0, 125.0),
                        is_crit=self.is_crit,
                    )
                )
                died = not enemy.alive
                if died and hasattr(enemy, "notify_death_sound"):
                    enemy.notify_death_sound()
                enemy.spawn_splatter(particles, stains, rng, heavy=died)
                if died and not enemy.death_splattered:
                    enemy.death_splattered = True
                    enemy.spawn_dismantle_pieces(pieces, rng)
                self.active = False
                return

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        if not self.active:
            return
        sx = int(round(self.x - cam_x))
        sy = int(round(self.y))
        if sx < -30 or sx > screen.get_width() + 30:
            return

        blade_col = (255, 165, 64) if self.is_crit else (228, 236, 248)
        outline_col = (12, 14, 20)
        arm_len = 6.0
        for idx in range(4):
            ang = self.spin + idx * (math.pi * 0.5)
            perp = ang + math.pi * 0.5
            tip_x = sx + math.cos(ang) * arm_len
            tip_y = sy + math.sin(ang) * arm_len
            side1_x = sx + math.cos(perp) * 2.0
            side1_y = sy + math.sin(perp) * 2.0
            side2_x = sx - math.cos(perp) * 2.0
            side2_y = sy - math.sin(perp) * 2.0
            pts = [
                (sx, sy),
                (int(round(side1_x)), int(round(side1_y))),
                (int(round(tip_x)), int(round(tip_y))),
                (int(round(side2_x)), int(round(side2_y))),
            ]
            pygame.draw.polygon(screen, outline_col, pts)
            pygame.draw.polygon(screen, blade_col, pts)
        pygame.draw.circle(
            screen, TEAM_COLORS.get(self.team, (255, 214, 54)), (sx, sy), 2
        )


class DamagePopup:
    def __init__(
        self,
        x: float,
        y: float,
        text: str,
        color: tuple[int, int, int],
        vx: float = 0.0,
        vy: float = -85.0,
        is_crit: bool = False,
    ):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.vx = vx
        self.vy = vy
        self.is_crit = is_crit
        self.age = 0.0
        self.max_age = 0.72
        self.active = True

    def update(self, dt: float) -> None:
        if not self.active:
            return
        self.age += dt
        if self.age >= self.max_age:
            self.active = False
            return
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 190.0 * dt
        self.vx *= 0.94

    def draw(
        self,
        screen: pygame.Surface,
        cam_x: float,
        font: pygame.font.Font,
    ) -> None:
        if not self.active:
            return
        sx = int(round(self.x - cam_x))
        sy = int(round(self.y))
        if sx < -60 or sx > screen.get_width() + 60:
            return
        surf = font.render(self.text, True, self.color)
        shadow = font.render(self.text, True, (14, 14, 18))
        draw_x = sx - surf.get_width() // 2
        draw_y = sy - surf.get_height() // 2
        screen.blit(shadow, (draw_x + 1, draw_y + 1))
        screen.blit(surf, (draw_x, draw_y))


class MagicExplosion:
    def __init__(
        self,
        x: float,
        y: float,
        max_radius: float = 75.0,
        outer_color: tuple[int, int, int] = (245, 165, 36),
        core_color: tuple[int, int, int] = (255, 238, 150),
        duration: float = 0.34,
    ):
        self.x = x
        self.y = y
        self.max_radius = max(12.0, float(max_radius))
        self.outer_color = outer_color
        self.core_color = core_color
        self.age = 0.0
        self.max_age = max(0.08, float(duration))
        self.active = True
        self._sparks: list[tuple[float, float, float]] = []
        for idx in range(10):
            ang = (math.tau / 10.0) * idx + random.uniform(-0.18, 0.18)
            dist_ratio = random.uniform(0.55, 1.0)
            spark_r = random.uniform(2.5, 4.5)
            self._sparks.append((ang, dist_ratio, spark_r))

    def update(self, dt: float) -> bool:
        if not self.active or dt <= 0.0:
            return self.active
        self.age += dt
        if self.age >= self.max_age:
            self.active = False
            return False
        return True

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        if not self.active:
            return
        sx = int(round(self.x - cam_x))
        sy = int(round(self.y))
        margin = int(self.max_radius) + 24
        if sx < -margin or sx > screen.get_width() + margin:
            return

        progress = max(0.0, min(1.0, self.age / self.max_age))
        fade = 1.0 - progress
        ease_out = 1.0 - ((1.0 - progress) ** 2.2)

        cur_radius = max(4.0, self.max_radius * ease_out)
        core_radius = max(
            2.0, self.max_radius * 0.45 * (1.0 - progress * 0.65) * fade
        )

        surf_size = int(math.ceil(self.max_radius * 2.0 + 20.0))
        half = surf_size // 2
        fx_surf = pygame.Surface((surf_size, surf_size), pygame.SRCALPHA)

        core_alpha = max(0, min(255, int(round(195 * fade))))
        if core_radius >= 2.0 and core_alpha > 0:
            pygame.draw.circle(
                fx_surf,
                (*self.core_color, core_alpha),
                (half, half),
                int(round(core_radius)),
            )

        ring_alpha = max(0, min(255, int(round(235 * fade))))
        ring_w = max(2, int(round(6.0 * fade + 1.0)))
        if ring_alpha > 0:
            pygame.draw.circle(
                fx_surf,
                (*self.outer_color, ring_alpha),
                (half, half),
                int(round(cur_radius)),
                width=ring_w,
            )

        spark_alpha = max(0, min(255, int(round(220 * fade))))
        if spark_alpha > 0:
            for ang, dist_ratio, spark_r in self._sparks:
                dist = cur_radius * dist_ratio
                px = half + math.cos(ang) * dist
                py = half + math.sin(ang) * dist
                pygame.draw.circle(
                    fx_surf,
                    (*self.core_color, spark_alpha),
                    (int(round(px)), int(round(py))),
                    max(1, int(round(spark_r * fade))),
                )

        screen.blit(fx_surf, (sx - half, sy - half))