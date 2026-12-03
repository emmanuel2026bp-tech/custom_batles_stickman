# modulo de gran importancia en el funcionamiento de las unidades, no alterar ni borrar contenido

import math
import random
from typing import TYPE_CHECKING

import pygame

from combat_effects import (
    ArrowProjectile,
    BloodPuddle,
    ChargeTrail,
    DamagePopup,
    GiantSlamEffect,
    ImpactDust,
    LimbPiece,
    LooseEarthParticle,
    MagicExplosion,
    ShurikenProjectile,
    SplatterParticle,
    spawn_giant_slam_effects,
)
from game_config import TEAM_COLORS, UNIT_STATS
from sound_effects import (
    play_crit_hit_sound,
    play_giant_slam_sound,
    play_jugger_hit_sound,
    play_leap_attack_sound,
    play_magikill_explosion_sound,
    play_ninja_dodge_sound,
    play_ninja_slash_sound,
    play_shield_block_sound,
    play_shuriken_throw_sound,
    play_spear_thrust_sound,
    play_sword_clash_sound,
    play_unit_death_sound,
)
from unit_visuals import draw_fighter_visual

if TYPE_CHECKING:
    pass

LEAP_POPUP_COLOR: tuple[int, int, int] = (255, 140, 24)
CRIT_POPUP_COLOR: tuple[int, int, int] = (255, 132, 20)
CHARGE_POPUP_COLOR: tuple[int, int, int] = (255, 185, 45)
MAGIKILL_POPUP_COLOR: tuple[int, int, int] = (255, 198, 52)
SUMMON_POPUP_COLOR: tuple[int, int, int] = (145, 225, 255)
STUN_POPUP_COLOR: tuple[int, int, int] = (255, 232, 85)
STUN_STAR_COLOR: tuple[int, int, int] = (255, 226, 68)
STUN_STAR_OUTLINE: tuple[int, int, int] = (140, 88, 12)
BLOCK_POPUP_COLOR: tuple[int, int, int] = (165, 210, 255)
DODGE_POPUP_COLOR: tuple[int, int, int] = (140, 235, 255)
AMMO_DOT_COLOR: tuple[int, int, int] = (120, 225, 255)
AMMO_DOT_OUTLINE: tuple[int, int, int] = (16, 22, 34)
RELOAD_BAR_BG: tuple[int, int, int] = (18, 20, 26)
RELOAD_BAR_FILL: tuple[int, int, int] = (92, 205, 255)
RELOAD_BAR_BORDER: tuple[int, int, int] = (210, 226, 242)
JUGGER_GLOBAL_BLOCK_CHANCE: float = 0.25
JUGGER_KNOCKBACK_PX: float = 14.0
JUGGER_CHARGE_KNOCKBACK_PX: float = 42.0
JUGGER_CRIT_KNOCKBACK_MULT: float = 1.30
JUGGER_HEAVY_TARGET_MULT: float = 0.55
JUGGER_CHARGE_TRIGGER_DIST_PX: float = 300.0
JUGGER_CHARGE_CHANCE: float = 0.25
JUGGER_CHARGE_SPEED_MULT: float = 2.0
JUGGER_CHARGE_DAMAGE_MULT: float = 1.50
JUGGER_CHARGE_STUN_DURATION: float = 2.0
STUN_IMMUNITY_DURATION: float = 1.0
JUGGER_CHARGE_MAX_DURATION: float = 1.25
JUGGER_CHARGE_ROLL_COOLDOWN: float = 15.0
JUGGER_CHARGE_TRAIL_INTERVAL: float = 0.035
GIANT_DEFAULT_POP_COST: int = 10
GIANT_DEFAULT_ATK: int = 35
GIANT_DEFAULT_HEAVY_ATK: int = 60
GIANT_DEFAULT_RANGE_PX: float = 60.0
GIANT_DEFAULT_SPEED_PX: float = 26.0
GIANT_DEFAULT_COOLDOWN: float = 2.4
GIANT_DEFAULT_VISUAL_SCALE: float = 1.55
GIANT_DEFAULT_AOE_MAX_TARGETS: int = 4
GIANT_DEFAULT_AOE_RADIUS_PX: float = 78.0
GIANT_DEFAULT_HIT_STUN_DURATION: float = 3.0
GIANT_DEFAULT_KNOCKBACK_PX: float = 120.0
GIANT_DEFAULT_AOE_KNOCKBACK_PX: float = 120.0
GIANT_BODY_GAP_PX: float = 24.0
MAGIKILL_DEFAULT_KNOCKBACK_PX: float = 55.0
MAGIKILL_DEFAULT_EXPLOSION_RADIUS_PX: float = 75.0
MAGIKILL_DEFAULT_EXPLOSION_KNOCKBACK_PX: float = 65.0
MAGIKILL_MAX_EXPLOSION_TARGETS: int = 5
MAGIKILL_EXPLOSION_STUN_DURATION: float = 2.0
MAGIKILL_DEATH_EXPLOSION_DAMAGE: int = 60
MAGIKILL_SUMMON_COOLDOWN: float = 8.0
MAGIKILL_SUMMON_LEAD_PX: float = 16.0
MINI_SWORD_STAT_MULT: float = 0.50
MINI_SWORD_SPEED: float = 50.0
MINI_SWORD_VISUAL_SCALE: float = 0.65
ECLIPSO_FLIGHT_ALTITUDE_PX: float = 120.0
MIN_ENEMY_GAP_PX: float = 8.0
ARROW_PROJECTILE_SPEED: float = 560.0
SHURIKEN_PROJECTILE_SPEED: float = 460.0
NINJA_MAX_SHURIKENS: int = 3
NINJA_SHURIKEN_RELOAD_SECONDS: float = 3.0


def predict_aim_point(
    origin_x: float,
    origin_y: float,
    target_x: float,
    target_y: float,
    target_vx: float,
    target_vy: float,
    projectile_speed: float,
    lead_factor: float = 0.75,
    max_lead_time: float = 0.75,
) -> tuple[float, float]:
    if projectile_speed <= 1.0:
        return target_x, target_y

    dist = math.hypot(target_x - origin_x, target_y - origin_y)
    t = min(max_lead_time, dist / projectile_speed)

    pred_x = target_x + target_vx * t
    pred_y = target_y + target_vy * t
    t = min(
        max_lead_time,
        math.hypot(pred_x - origin_x, pred_y - origin_y) / projectile_speed,
    )

    aim_x = target_x + target_vx * t * lead_factor
    aim_y = target_y + target_vy * t * lead_factor
    return aim_x, aim_y


def _draw_four_point_star(
    surface: pygame.Surface,
    cx: float,
    cy: float,
    outer_r: float,
    inner_r: float,
    rotation_rad: float,
    fill_color: tuple[int, int, int],
    outline_color: tuple[int, int, int],
) -> None:
    points: list[tuple[float, float]] = []
    for i in range(8):
        radius = outer_r if i % 2 == 0 else inner_r
        angle = rotation_rad + i * (math.pi / 4.0)
        points.append((cx + math.cos(angle) * radius, cy + math.sin(angle) * radius))
    int_points = [(int(round(px)), int(round(py))) for px, py in points]
    pygame.draw.polygon(surface, fill_color, int_points)
    pygame.draw.polygon(surface, outline_color, int_points, 1)


def _draw_stun_stars_overlay(
    screen: pygame.Surface,
    screen_x: float,
    head_y: float,
    stun_timer: float,
) -> None:
    if stun_timer <= 0.0:
        return
    orbit_time = pygame.time.get_ticks() * 0.0065
    orbit_rx = 12.0
    orbit_ry = 4.2
    center_y = head_y - 12.0

    for idx in range(2):
        phase = orbit_time + idx * math.pi
        star_x = screen_x + math.cos(phase) * orbit_rx
        star_y = center_y + math.sin(phase) * orbit_ry
        spin_angle = orbit_time * 2.2 + idx * 1.1
        _draw_four_point_star(
            screen,
            star_x,
            star_y,
            outer_r=5.2,
            inner_r=2.1,
            rotation_rad=spin_angle,
            fill_color=STUN_STAR_COLOR,
            outline_color=STUN_STAR_OUTLINE,
        )


def _draw_ninja_ammo_overlay(
    screen: pygame.Surface,
    screen_x: int,
    top_ref_y: int,
    shurikens_remaining: int,
    max_shurikens: int,
    reload_timer: float,
    reload_duration: float,
) -> None:
    if max_shurikens <= 0:
        return

    if shurikens_remaining > 0:
        spacing = 7
        total_w = (max_shurikens - 1) * spacing
        start_x = screen_x - total_w // 2
        dot_y = top_ref_y - 6
        for idx in range(max_shurikens):
            cx = start_x + idx * spacing
            if idx < shurikens_remaining:
                pygame.draw.circle(screen, AMMO_DOT_OUTLINE, (cx, dot_y), 3)
                pygame.draw.circle(screen, AMMO_DOT_COLOR, (cx, dot_y), 2)
        return

    if reload_timer > 0.0 and reload_duration > 0.0:
        progress = max(0.0, min(1.0, 1.0 - (reload_timer / reload_duration)))
        bar_w = 24
        bar_h = 3
        bx = screen_x - bar_w // 2
        by = top_ref_y - 7
        pygame.draw.rect(
            screen,
            RELOAD_BAR_BG,
            pygame.Rect(bx - 1, by - 1, bar_w + 2, bar_h + 2),
        )
        fill_w = int(round(bar_w * progress))
        if fill_w > 0:
            pygame.draw.rect(
                screen,
                RELOAD_BAR_FILL,
                pygame.Rect(bx, by, fill_w, bar_h),
            )
        pygame.draw.rect(
            screen,
            RELOAD_BAR_BORDER,
            pygame.Rect(bx - 1, by - 1, bar_w + 2, bar_h + 2),
            width=1,
        )


class Fighter:
    def __init__(
        self,
        kind: str,
        team: str,
        x: float,
        ground_y: int,
        idx: int,
        *,
        is_mini_sword: bool = False,
    ):
        cfg = UNIT_STATS.get(kind, UNIT_STATS["sword"])
        self.kind = kind
        self.team = team
        self.x = x
        self._last_safe_x = x
        self.vx = 0.0
        self.vy = 0.0
        self.ground_y = ground_y
        self.idx = idx
        cfg_subdito = bool(cfg.get("is_subdito", False))
        self.is_subdito = bool(cfg_subdito or kind in ("subdito", "minibon"))
        self.is_mini_sword = bool(
            is_mini_sword and kind == "minibon" and not self.is_subdito
        )
        default_scale = (
            GIANT_DEFAULT_VISUAL_SCALE
            if kind == "giant"
            else (MINI_SWORD_VISUAL_SCALE if self.is_mini_sword else 1.0)
        )
        cfg_scale = cfg.get("visual_scale")
        if isinstance(cfg_scale, (int, float)):
            self.visual_scale = float(cfg_scale)
        else:
            self.visual_scale = default_scale
        self.advance_ahead_of_magikill = bool(
            cfg.get("advance_ahead_of_magikill", self.is_subdito)
        )
        self.magikill_lead_px = float(
            cfg.get("magikill_lead_px", MAGIKILL_SUMMON_LEAD_PX)
        )
        default_weight = "pesado" if kind == "giant" else "ligero"
        self.weight = str(cfg.get("weight", default_weight))
        self.movement = str(cfg.get("movement", "terrestre"))
        self.role = str(
            cfg.get(
                "role",
                "distancia" if kind in ("archidon", "eclipsor") else "cuerpo_a_cuerpo",
            )
        )
        default_pop = GIANT_DEFAULT_POP_COST if kind == "giant" else 1
        self.pop = int(cfg.get("pop", default_pop))
        base_hp = int(cfg["hp"])
        base_atk = (
            GIANT_DEFAULT_ATK
            if kind == "giant"
            else int(cfg["atk"])
        )
        default_speed = (
            GIANT_DEFAULT_SPEED_PX
            if kind == "giant"
            else (MINI_SWORD_SPEED if self.is_mini_sword else 60.0)
        )
        base_speed = float(cfg.get("speed", default_speed))
        if self.is_mini_sword:
            self.max_hp = max(1, int(round(base_hp * MINI_SWORD_STAT_MULT)))
            self.atk = max(1, int(round(base_atk * MINI_SWORD_STAT_MULT)))
            self.speed = MINI_SWORD_SPEED
        else:
            self.max_hp = max(1, base_hp)
            self.atk = max(1, base_atk)
            self.speed = base_speed
        self.hp = self.max_hp
        default_range = GIANT_DEFAULT_RANGE_PX if kind == "giant" else 20.0
        self.attack_range = float(cfg.get("range", default_range))
        self.ranged_range = float(cfg.get("ranged_range", 0.0))
        self.shuriken_damage_mult = float(cfg.get("shuriken_damage_mult", 0.50))
        self.aoe_max_targets = int(
            cfg.get("aoe_max_targets", GIANT_DEFAULT_AOE_MAX_TARGETS)
        )
        self.aoe_radius = float(
            cfg.get("aoe_radius", GIANT_DEFAULT_AOE_RADIUS_PX)
        )
        self.aoe_knockback = float(
            cfg.get("aoe_knockback", GIANT_DEFAULT_AOE_KNOCKBACK_PX)
        )
        self.hit_stun_duration = (
            GIANT_DEFAULT_HIT_STUN_DURATION
            if kind == "giant"
            else float(cfg.get("hit_stun_duration", GIANT_DEFAULT_HIT_STUN_DURATION))
        )
        self.explosion_radius = float(
            cfg.get("explosion_radius", MAGIKILL_DEFAULT_EXPLOSION_RADIUS_PX)
        )
        self.explosion_knockback = float(
            cfg.get(
                "explosion_knockback",
                MAGIKILL_DEFAULT_EXPLOSION_KNOCKBACK_PX,
            )
        )
        self.max_explosion_targets = int(
            cfg.get("max_explosion_targets", MAGIKILL_MAX_EXPLOSION_TARGETS)
        )
        self.explosion_stun_duration = float(
            cfg.get("explosion_stun_duration", MAGIKILL_EXPLOSION_STUN_DURATION)
        )
        self.death_explosion_damage = int(
            cfg.get("death_explosion_damage", MAGIKILL_DEATH_EXPLOSION_DAMAGE)
        )
        self.summon_cooldown = float(
            cfg.get("summon_cooldown", MAGIKILL_SUMMON_COOLDOWN)
        )
        self.summon_kind = str(cfg.get("summon_kind", "subdito"))
        self.summon_is_mini_sword = bool(cfg.get("summon_is_mini_sword", False))
        self.summon_lead_px = float(
            cfg.get("summon_lead_px", MAGIKILL_SUMMON_LEAD_PX)
        )
        # Empieza en 0.0 para invocar de inmediato cuando el cooldown lo permite
        self.summon_timer = 0.0
        self.max_shurikens = NINJA_MAX_SHURIKENS if kind == "ninja" else 0
        self.shurikens_remaining = self.max_shurikens
        self.shuriken_reload_duration = NINJA_SHURIKEN_RELOAD_SECONDS
        self.shuriken_reload_timer = 0.0
        default_cd = GIANT_DEFAULT_COOLDOWN if kind == "giant" else 1.0
        self.cooldown = float(cfg.get("cooldown", default_cd))
        self.arrow_block_chance = float(cfg.get("arrow_block_chance", 0.0))
        self.global_block_chance = float(
            cfg.get(
                "global_block_chance",
                JUGGER_GLOBAL_BLOCK_CHANCE
                if kind == "juggerknight"
                else 0.0,
            )
        )
        self.leap_attack_chance = float(
            cfg.get("leap_attack_chance", 0.20 if kind == "sword" else 0.0)
        )
        self.leap_damage_mult = float(cfg.get("leap_damage_mult", 1.40))
        self.crit_chance = float(cfg.get("crit_chance", 0.0))
        self.crit_damage_mult = float(cfg.get("crit_damage_mult", 1.25))
        if kind == "giant":
            default_kb = GIANT_DEFAULT_KNOCKBACK_PX
        elif kind == "magikill":
            default_kb = MAGIKILL_DEFAULT_KNOCKBACK_PX
        else:
            default_kb = JUGGER_KNOCKBACK_PX
        self.knockback = float(cfg.get("knockback", default_kb))
        self.knockback_immune = bool(
            cfg.get("knockback_immune", kind == "giant")
        )
        self.stun_immune = bool(cfg.get("stun_immune", kind == "giant"))
        self.charge_knockback = float(
            cfg.get("charge_knockback", JUGGER_CHARGE_KNOCKBACK_PX)
        )
        self.crit_knockback_mult = float(
            cfg.get("crit_knockback_mult", JUGGER_CRIT_KNOCKBACK_MULT)
        )
        self.charge_trigger_dist = float(
            cfg.get("charge_trigger_dist", JUGGER_CHARGE_TRIGGER_DIST_PX)
        )
        self.charge_chance = float(
            cfg.get("charge_chance", JUGGER_CHARGE_CHANCE)
        )
        self.charge_speed_mult = float(
            cfg.get("charge_speed_mult", JUGGER_CHARGE_SPEED_MULT)
        )
        self.charge_damage_mult = float(
            cfg.get("charge_damage_mult", JUGGER_CHARGE_DAMAGE_MULT)
        )
        self.charge_stun_duration = float(
            cfg.get("charge_stun_duration", JUGGER_CHARGE_STUN_DURATION)
        )
        self.stun_immunity_duration = float(
            cfg.get("stun_immunity_duration", STUN_IMMUNITY_DURATION)
        )
        self.ninja_dodge_chance = (
            self.arrow_block_chance if kind == "ninja" else 0.0
        )
        self.team_color: tuple[int, int, int] = TEAM_COLORS.get(
            team, (255, 214, 54)
        )
        if bool(cfg.get("team_colored", False)) and self._is_subdito_unit():
            self.color: tuple[int, int, int] = self.team_color
        else:
            self.color: tuple[int, int, int] = cfg["color"]
        self.vs_mult: dict[str, float] = dict(cfg.get("vs_mult", {}))
        if kind == "giant":
            self.vs_mult["pesado"] = GIANT_DEFAULT_HEAVY_ATK / float(
                max(1, self.atk)
            )
        self.atk_timer = 0.0
        self.hit_flash = 0.0
        self.walk_phase = float(idx) * 0.7
        self.death_splattered = False
        self.death_explosion_triggered = False
        self.death_sound_played = False
        self.leap_timer = 0.0
        self.leap_duration = 0.28
        self.leap_height = 18.0
        self.pile_offset_y = 0.0
        self.is_charging = False
        self.charge_timer = 0.0
        self.charge_roll_cooldown = 0.0
        self.charge_trail_timer = 0.0
        self.stun_timer = 0.0
        self.stun_immunity_timer = 0.0
        self._stun_cycle_active = False
        self._pending_stun_immunity = 0.0
        self.last_attack_was_leap = False
        self.last_attack_was_crit = False
        self.last_attack_was_charge = False

    @property
    def alive(self) -> bool:
        return self.hp > 0

    @property
    def is_flying(self) -> bool:
        return self.kind == "eclipsor" or self.movement == "volador"

    @property
    def can_target_flying(self) -> bool:
        return (
            self.kind in ("archidon", "eclipsor", "magikill")
            or self.role == "distancia"
        )

    @property
    def is_stunned(self) -> bool:
        return self.stun_timer > 0.0 and not self.stun_immune

    @property
    def is_stun_immune(self) -> bool:
        return self.stun_immune or self.stun_immunity_timer > 0.0

    @property
    def in_stun_cycle(self) -> bool:
        if self.stun_immune:
            return False
        return (
            self._stun_cycle_active
            or self.is_stunned
            or self.is_stun_immune
        )

    def _is_subdito_unit(self) -> bool:
        return bool(
            self.is_subdito
            or self.kind in ("subdito", "minibon")
        )

    def _is_magikill_unit(self) -> bool:
        return self.kind == "magikill" or "magik" in self.kind.lower()

    def _update_ninja_shuriken_ammo(self, dt: float) -> None:
        if self.kind != "ninja" or dt <= 0.0:
            return
        if self.shurikens_remaining > 0:
            self.shuriken_reload_timer = 0.0
            return
        if self.shuriken_reload_timer <= 0.0:
            self.shuriken_reload_timer = self.shuriken_reload_duration
            return
        self.shuriken_reload_timer = max(0.0, self.shuriken_reload_timer - dt)
        if self.shuriken_reload_timer == 0.0:
            self.shurikens_remaining = self.max_shurikens

    def _current_vertical_velocity(self) -> float:
        if not self.alive or self.is_stunned or not self.is_flying:
            return 0.0
        time_sec = pygame.time.get_ticks() * 0.001
        return math.cos(time_sec * 4.5 + self.walk_phase) * 4.5 * 4.5

    def _filter_targetable_enemies(
        self, enemies: list["Fighter"], *, allow_ranged_shuriken: bool = False
    ) -> list["Fighter"]:
        """El Ninja nunca golpea voladores cuerpo a cuerpo; con sus estrellas sí puede atacarlos."""
        if self.kind == "ninja":
            if allow_ranged_shuriken and self.shurikens_remaining > 0:
                return [e for e in enemies if e.alive]
            return [e for e in enemies if e.alive and not e.is_flying]

        if self.can_target_flying:
            return [e for e in enemies if e.alive]
        return [e for e in enemies if e.alive and not e.is_flying]

    def try_apply_stun(
        self,
        duration: float = JUGGER_CHARGE_STUN_DURATION,
        immunity_duration: float = STUN_IMMUNITY_DURATION,
    ) -> bool:
        """Inicia el ciclo de aturdimiento si la unidad no es inmune y no hay otro ciclo activo."""
        if self.stun_immune or not self.alive:
            return False
        clean_duration = max(0.0, float(duration))
        clean_immunity = max(0.0, float(immunity_duration))
        if self.in_stun_cycle or clean_duration <= 0.0:
            return False

        self._stun_cycle_active = True
        self.stun_timer = clean_duration
        self._pending_stun_immunity = clean_immunity
        self.stun_immunity_timer = 0.0
        self.is_charging = False
        self.charge_timer = 0.0
        self.charge_trail_timer = 0.0
        self.vx = 0.0
        self.vy = 0.0
        return True

    def update_stun_cycle(self, dt: float) -> None:
        """Avanza el aturdimiento y luego la inmunidad sin reinicios."""
        if self.stun_immune:
            self.stun_timer = 0.0
            self.stun_immunity_timer = 0.0
            self._stun_cycle_active = False
            self._pending_stun_immunity = 0.0
            return

        if self.stun_timer > 0.0:
            self.stun_timer = max(0.0, self.stun_timer - dt)
            if self.stun_timer == 0.0:
                if self._pending_stun_immunity > 0.0:
                    self.stun_immunity_timer = self._pending_stun_immunity
                    self._pending_stun_immunity = 0.0
                else:
                    self._stun_cycle_active = False
            return

        if self.stun_immunity_timer > 0.0:
            self.stun_immunity_timer = max(0.0, self.stun_immunity_timer - dt)
            if self.stun_immunity_timer == 0.0:
                self._stun_cycle_active = False
            return

        self._stun_cycle_active = False

    def _apply_knockback_to_target(
        self,
        target: "Fighter",
        push_dir: float,
        base_knockback: float,
        world_w: int,
        *,
        heavy_scale: float = JUGGER_HEAVY_TARGET_MULT,
        blockers: list["Fighter"] | None = None,
    ) -> None:
        """Empuja horizontalmente hacia atrás a un objetivo terrestre no inmune dentro de los límites de la arena."""
        if (
            not target.alive
            or target.is_flying
            or target.knockback_immune
            or base_knockback <= 0.0
        ):
            return
        dir_sign = 1.0 if push_dir >= 0.0 else -1.0
        weight_mult = (
            heavy_scale
            if UNIT_STATS.get(target.kind, {}).get("weight") == "pesado"
            else 1.0
        )
        delta_x = dir_sign * base_knockback * weight_mult
        prev_target_x = target.x
        target.x = max(60.0, min(float(world_w - 60), target.x + delta_x))
        if blockers:
            for blocker in blockers:
                if not blocker.alive or blocker.kind != "giant":
                    continue
                if prev_target_x <= blocker.x and target.x > blocker.x - GIANT_BODY_GAP_PX:
                    target.x = max(60.0, blocker.x - GIANT_BODY_GAP_PX)
                elif prev_target_x >= blocker.x and target.x < blocker.x + GIANT_BODY_GAP_PX:
                    target.x = min(float(world_w - 60), blocker.x + GIANT_BODY_GAP_PX)

    def notify_death_sound(self) -> None:
        if not self.death_sound_played:
            self.death_sound_played = True
            play_unit_death_sound()

    def try_ninja_dodge(self, rng: random.Random) -> bool:
        if self.kind != "ninja" or self.ninja_dodge_chance <= 0.0:
            return False
        if rng.random() < self.ninja_dodge_chance:
            play_ninja_dodge_sound()
            return True
        return False

    def try_global_block(
        self, attacker_kind: str, rng: random.Random
    ) -> bool:
        if self.kind == "ninja":
            return False
        _ = attacker_kind
        if self.kind != "juggerknight" or self.global_block_chance <= 0.0:
            return False
        return rng.random() < self.global_block_chance

    def try_block_arrow_from_kind(
        self, attacker_kind: str, rng: random.Random
    ) -> bool:
        if self.kind == "ninja":
            return False
        if self.try_global_block(attacker_kind, rng):
            return True
        if attacker_kind not in ("archidon", "eclipsor") or self.arrow_block_chance <= 0.0:
            return False
        return rng.random() < self.arrow_block_chance

    def spawn_charge_trail(
        self,
        trails: list[ChargeTrail],
        direction: float,
        rng: random.Random,
    ) -> None:
        if self.kind != "juggerknight" or not self.is_charging:
            return
        trail_x = self.x - direction * rng.uniform(4.0, 10.0)
        trails.append(
            ChargeTrail(
                trail_x,
                float(self.ground_y) + self.pile_offset_y,
                direction,
                self.team_color,
            )
        )
        if len(trails) > 300:
            del trails[: len(trails) - 300]

    def spawn_charge_impact_dust(
        self,
        dust_list: list[ImpactDust] | None,
        impact_x: float,
        direction: float,
        rng: random.Random,
    ) -> None:
        if dust_list is None:
            return
        base_y = float(self.ground_y)
        for _ in range(9):
            spread_dir = direction if rng.random() < 0.7 else -direction
            vx = spread_dir * rng.uniform(45.0, 155.0) + rng.uniform(-35.0, 35.0)
            vy = -rng.uniform(25.0, 95.0)
            rad = rng.uniform(3.0, 6.5)
            dust_list.append(
                ImpactDust(
                    impact_x + rng.uniform(-8.0, 8.0),
                    base_y - rng.uniform(0.0, 5.0),
                    vx,
                    vy,
                    rad,
                )
            )
        if len(dust_list) > 300:
            del dust_list[: len(dust_list) - 300]

    def _perform_giant_area_slam(
        self,
        primary_target: "Fighter",
        live_enemies: list["Fighter"],
        direction: float,
        world_w: int,
        particles: list[SplatterParticle],
        stains: list[BloodPuddle],
        pieces: list[LimbPiece],
        popups: list[DamagePopup],
        dust: list[ImpactDust] | None,
        rng: random.Random,
        earth_particles: list[LooseEarthParticle] | None = None,
        slam_effects: list[GiantSlamEffect] | None = None,
    ) -> None:
        """Golpea al objetivo principal y hasta (aoe_max_targets - 1) enemigos cercanos con empuje hacia atrás y aturdimiento."""
        max_targets = max(1, self.aoe_max_targets)
        radius_sq = max(0.0, self.aoe_radius) ** 2
        impact_x = primary_target.x

        candidates: list[tuple[float, "Fighter"]] = []
        for enemy in live_enemies:
            if enemy is primary_target or not enemy.alive:
                continue
            dx = enemy.x - impact_x
            dist_sq = dx * dx
            if dist_sq <= radius_sq:
                candidates.append((dist_sq, enemy))

        candidates.sort(key=lambda item: item[0])
        victims = [primary_target] + [e for _, e in candidates[: max_targets - 1]]

        self._play_attack_sound()
        spawn_giant_slam_effects(
            impact_x,
            primary_target.ground_y,
            direction,
            self.aoe_radius,
            earth_particles,
            dust,
            slam_effects,
            rng,
            accent_color=CHARGE_POPUP_COLOR,
        )

        for enemy in victims:
            if not enemy.alive:
                continue
            if enemy.try_global_block(self.kind, rng):
                play_shield_block_sound()
                enemy.hit_flash = 0.08
                alt_offset = ECLIPSO_FLIGHT_ALTITUDE_PX if enemy.is_flying else 0.0
                popups.append(
                    DamagePopup(
                        enemy.x + rng.uniform(-5.0, 5.0),
                        float(enemy.ground_y - alt_offset - 46.0),
                        "BLOQUEO!",
                        BLOCK_POPUP_COLOR,
                        vx=rng.uniform(-24.0, 24.0),
                        vy=-rng.uniform(75.0, 105.0),
                    )
                )
                continue

            dmg = self.compute_damage_against(enemy, rng)
            dmg_taken = min(enemy.hp, dmg)
            enemy.hp = max(0, enemy.hp - dmg)
            enemy.hit_flash = 0.16

            kb_force = (
                self.knockback
                if enemy is primary_target
                else max(self.knockback, self.aoe_knockback)
            )
            rel_x = enemy.x - self.x
            if abs(rel_x) > 0.5:
                kb_dir = 1.0 if rel_x > 0.0 else -1.0
            else:
                kb_dir = -direction if abs(direction) > 0.0 else 1.0
            self._apply_knockback_to_target(
                enemy,
                kb_dir,
                kb_force,
                world_w,
                blockers=[self],
            )

            stun_applied = False
            if enemy.alive and self.hit_stun_duration > 0.0:
                stun_applied = enemy.try_apply_stun(
                    duration=self.hit_stun_duration,
                    immunity_duration=enemy.stun_immunity_duration,
                )

            alt_offset = ECLIPSO_FLIGHT_ALTITUDE_PX if enemy.is_flying else 0.0
            popups.append(
                DamagePopup(
                    enemy.x + rng.uniform(-6.0, 6.0),
                    float(enemy.ground_y - alt_offset - 46.0),
                    f"GARROTE -{dmg_taken}!",
                    CHARGE_POPUP_COLOR,
                    vx=rng.uniform(-35.0, 35.0),
                    vy=-rng.uniform(80.0, 125.0),
                    is_crit=True,
                )
            )
            if stun_applied:
                popups.append(
                    DamagePopup(
                        enemy.x + rng.uniform(-5.0, 5.0),
                        float(enemy.ground_y - alt_offset - 60.0),
                        "ATURDIDO!",
                        STUN_POPUP_COLOR,
                        vx=rng.uniform(-18.0, 18.0),
                        vy=-rng.uniform(65.0, 90.0),
                    )
                )

            died = not enemy.alive
            if died:
                enemy.notify_death_sound()
            enemy.spawn_splatter(particles, stains, rng, heavy=died)
            if died and not enemy.death_splattered:
                enemy.death_splattered = True
                enemy.spawn_dismantle_pieces(pieces, rng)

    def spawn_magikill_explosion_dust(
        self,
        dust_list: list[ImpactDust] | None,
        center_x: float,
        center_y: float,
        rng: random.Random,
    ) -> None:
        if dust_list is None:
            return
        for _ in range(14):
            angle = rng.uniform(0.0, math.tau)
            speed = rng.uniform(55.0, 195.0)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed * 0.75 - rng.uniform(20.0, 65.0)
            rad = rng.uniform(3.5, 7.5)
            dust_list.append(
                ImpactDust(
                    center_x + rng.uniform(-10.0, 10.0),
                    center_y + rng.uniform(-8.0, 6.0),
                    vx,
                    vy,
                    rad,
                )
            )
        if len(dust_list) > 300:
            del dust_list[: len(dust_list) - 300]

    def _trigger_magikill_explosion(
        self,
        center_x: float,
        center_y: float,
        live_enemies: list["Fighter"],
        particles: list[SplatterParticle],
        stains: list[BloodPuddle],
        pieces: list[LimbPiece],
        popups: list[DamagePopup],
        dust: list[ImpactDust] | None,
        rng: random.Random,
        explosions: list[MagicExplosion] | None = None,
        *,
        world_w: int = 2400,
        is_kamikaze: bool = False,
        base_damage_override: int | None = None,
    ) -> None:
        """La explosión no puede ser bloqueada ni esquivada; aplica empuje hacia atrás y aturdimiento."""
        max_targets = max(1, self.max_explosion_targets)
        radius = max(0.0, self.explosion_radius)
        radius_sq = radius * radius

        candidates: list[tuple[float, "Fighter"]] = []
        for enemy in live_enemies:
            if not enemy.alive:
                continue
            enemy_y = (
                float(enemy.ground_y - ECLIPSO_FLIGHT_ALTITUDE_PX - 24.0)
                if enemy.is_flying
                else float(enemy.ground_y - 24.0)
            )
            dx = enemy.x - center_x
            dy = enemy_y - center_y
            dist_sq = dx * dx + dy * dy
            if dist_sq <= radius_sq:
                candidates.append((dist_sq, enemy))

        candidates.sort(key=lambda item: item[0])
        victims = [enemy for _, enemy in candidates[:max_targets]]

        play_magikill_explosion_sound()
        self.spawn_magikill_explosion_dust(dust, center_x, center_y, rng)
        if explosions is not None:
            explosions.append(
                MagicExplosion(
                    center_x,
                    center_y,
                    max_radius=radius,
                )
            )
            if len(explosions) > 120:
                del explosions[: len(explosions) - 120]

        stun_sec = max(0.0, float(self.explosion_stun_duration))
        fallback_dir = 1.0 if self.team == "A" else -1.0

        for enemy in victims:
            if base_damage_override is not None:
                dmg = max(
                    1,
                    int(
                        round(
                            base_damage_override
                            * self.vs_mult.get(enemy.kind, 1.0)
                        )
                    ),
                )
            else:
                dmg = self.compute_damage_against(enemy, rng)
            dmg_taken = min(enemy.hp, dmg)
            enemy.hp = max(0, enemy.hp - dmg)
            enemy.hit_flash = 0.16

            rel_x = enemy.x - center_x
            if abs(rel_x) > 0.5:
                kb_dir = 1.0 if rel_x > 0.0 else -1.0
            else:
                kb_dir = -fallback_dir
            kb_force = max(self.knockback, self.explosion_knockback)
            self._apply_knockback_to_target(
                enemy,
                kb_dir,
                kb_force,
                world_w,
                blockers=live_enemies,
            )

            stun_applied = False
            if enemy.alive and stun_sec > 0.0:
                stun_applied = enemy.try_apply_stun(
                    duration=stun_sec,
                    immunity_duration=enemy.stun_immunity_duration,
                )

            enemy_alt_offset = (
                ECLIPSO_FLIGHT_ALTITUDE_PX if enemy.is_flying else 0.0
            )
            prefix = "KAMIKAZE " if is_kamikaze else ""
            popups.append(
                DamagePopup(
                    enemy.x + rng.uniform(-6.0, 6.0),
                    float(enemy.ground_y - enemy_alt_offset - 44.0),
                    f"{prefix}EXPLOSION -{dmg_taken}!",
                    MAGIKILL_POPUP_COLOR,
                    vx=rng.uniform(-44.0, 44.0),
                    vy=-rng.uniform(90.0, 140.0),
                    is_crit=True,
                )
            )
            if stun_applied:
                popups.append(
                    DamagePopup(
                        enemy.x + rng.uniform(-5.0, 5.0),
                        float(enemy.ground_y - enemy_alt_offset - 58.0),
                        "ATURDIDO!",
                        STUN_POPUP_COLOR,
                        vx=rng.uniform(-18.0, 18.0),
                        vy=-rng.uniform(65.0, 90.0),
                    )
                )
            died = not enemy.alive
            if died:
                enemy.notify_death_sound()
            enemy.spawn_splatter(particles, stains, rng, heavy=died)
            if died and not enemy.death_splattered:
                enemy.death_splattered = True
                enemy.spawn_dismantle_pieces(pieces, rng)

    def _update_magikill_summon(
        self,
        dt: float,
        allies: list["Fighter"],
        enemies: list["Fighter"],
        world_w: int,
        popups: list[DamagePopup],
        rng: random.Random,
    ) -> None:
        """Invoca sin necesidad de tener enemigos en rango cuando el cooldown está listo."""
        if self.kind != "magikill" or dt <= 0.0:
            return

        self.summon_timer = max(0.0, self.summon_timer - dt)
        if self.summon_timer > 0.0:
            return

        self.summon_timer = max(0.5, self.summon_cooldown)
        spawn_dir = 1.0 if self.team == "A" else -1.0
        live_enemies = [e for e in enemies if e.alive]
        if live_enemies:
            nearest = min(live_enemies, key=lambda e: abs(e.x - self.x))
            if abs(nearest.x - self.x) > 1.0:
                spawn_dir = 1.0 if nearest.x >= self.x else -1.0

        lead_offset = max(0.0, self.summon_lead_px)
        spawn_x = max(
            60.0,
            min(
                float(world_w - 60),
                self.x + spawn_dir * max(18.0, lead_offset) + rng.uniform(-6.0, 6.0),
            ),
        )
        next_idx = (max((f.idx for f in allies + enemies), default=self.idx) + 1)
        summoned_kind = (
            self.summon_kind if self.summon_kind in UNIT_STATS else "subdito"
        )
        summoned_cfg = UNIT_STATS.get(summoned_kind, {})
        summoned_is_subdito = bool(
            summoned_cfg.get("is_subdito", False)
            or summoned_kind in ("subdito", "minibon")
        )
        use_mini_sword = bool(
            self.summon_is_mini_sword
            and summoned_kind == "minibon"
            and not summoned_is_subdito
        )
        subdito = Fighter(
            summoned_kind,
            self.team,
            spawn_x,
            self.ground_y,
            next_idx,
            is_mini_sword=use_mini_sword,
        )
        allies.append(subdito)

        popups.append(
            DamagePopup(
                spawn_x,
                float(self.ground_y - 46.0),
                "SÚBDITO!",
                SUMMON_POPUP_COLOR,
                vx=rng.uniform(-16.0, 16.0),
                vy=-rng.uniform(70.0, 95.0),
            )
        )

    def _update_jugger_charge_state(
        self, dt: float, dist: float, rng: random.Random
    ) -> None:
        if self.kind != "juggerknight" or self.is_stunned:
            self.is_charging = False
            self.charge_trail_timer = 0.0
            return

        self.charge_roll_cooldown = max(0.0, self.charge_roll_cooldown - dt)

        if self.is_charging:
            self.charge_timer -= dt
            if self.charge_timer <= 0.0:
                self.is_charging = False
                self.charge_timer = 0.0
                self.charge_trail_timer = 0.0
            return

        if (
            dist <= self.charge_trigger_dist
            and self.charge_roll_cooldown <= 0.0
            and self.charge_chance > 0.0
        ):
            self.charge_roll_cooldown = JUGGER_CHARGE_ROLL_COOLDOWN
            if rng.random() < self.charge_chance:
                self.is_charging = True
                self.charge_timer = JUGGER_CHARGE_MAX_DURATION
                self.charge_trail_timer = 0.0

    def compute_damage_against(
        self,
        target: "Fighter",
        rng: random.Random | None = None,
        damage_mult: float = 1.0,
    ) -> int:
        mult = self.vs_mult.get(target.kind, 1.0)
        if self.kind == "giant" and target.weight == "pesado":
            mult = max(
                mult,
                GIANT_DEFAULT_HEAVY_ATK / float(max(1, self.atk)),
            )
        leap_mult = 1.0
        crit_mult = 1.0
        charge_mult = 1.0
        self.last_attack_was_leap = False
        self.last_attack_was_crit = False
        self.last_attack_was_charge = False
        roll_rng = rng if rng is not None else random

        if (
            self.kind == "sword"
            and not self._is_subdito_unit()
            and self.leap_attack_chance > 0.0
        ):
            if roll_rng.random() < self.leap_attack_chance:
                leap_mult = self.leap_damage_mult
                self.last_attack_was_leap = True
                self.leap_timer = self.leap_duration

        if self.kind == "juggerknight" and self.is_charging:
            charge_mult = self.charge_damage_mult
            self.last_attack_was_charge = True

        if self.kind in ("ninja", "juggerknight") and self.crit_chance > 0.0:
            if roll_rng.random() < self.crit_chance:
                crit_mult = self.crit_damage_mult
                self.last_attack_was_crit = True

        return max(
            1,
            int(
                round(
                    self.atk
                    * mult
                    * leap_mult
                    * crit_mult
                    * charge_mult
                    * damage_mult
                )
            ),
        )

    def _apply_jugger_knockback(
        self,
        target: "Fighter",
        push_dir: float,
        world_w: int,
        is_crit: bool = False,
        is_charge: bool = False,
        blockers: list["Fighter"] | None = None,
    ) -> None:
        if (
            self.kind != "juggerknight"
            or not target.alive
            or target.is_stunned
            or target.is_flying
            or target.knockback_immune
        ):
            return
        base_kb = self.charge_knockback if is_charge else self.knockback
        kb = base_kb * (self.crit_knockback_mult if is_crit else 1.0)
        self._apply_knockback_to_target(
            target, push_dir, kb, world_w, blockers=blockers
        )

    def _prevent_enemy_pass_through(
        self,
        next_x: float,
        enemies: list["Fighter"],
    ) -> float:
        """Evita cruzar al otro lado de enemigos vivos al avanzar."""
        if self.is_flying and self.kind != "giant":
            return next_x
        dx = next_x - self.x
        if abs(dx) <= 1e-6:
            return next_x

        moving_right = dx > 0.0
        clamped_x = next_x

        for enemy in enemies:
            if not enemy.alive:
                continue
            involves_giant = self.kind == "giant" or enemy.kind == "giant"
            if enemy.is_flying and not involves_giant:
                continue
            gap = GIANT_BODY_GAP_PX if involves_giant else MIN_ENEMY_GAP_PX
            if moving_right:
                if self.x <= enemy.x + gap:
                    max_allowed_x = enemy.x - gap
                    if max_allowed_x >= self.x:
                        clamped_x = min(clamped_x, max_allowed_x)
                    else:
                        clamped_x = min(clamped_x, self.x)
            else:
                if self.x >= enemy.x - gap:
                    min_allowed_x = enemy.x + gap
                    if min_allowed_x <= self.x:
                        clamped_x = max(clamped_x, min_allowed_x)
                    else:
                        clamped_x = max(clamped_x, self.x)

        return clamped_x

    def _separate_overlapping_enemies(
        self,
        dt: float,
        enemies: list["Fighter"],
        world_w: int,
    ) -> None:
        """Separa suavemente si dos enemigos quedaron demasiado pegados o cruzados."""
        if self.is_flying and self.kind != "giant":
            return
        if self.knockback_immune:
            return
        for enemy in enemies:
            if not enemy.alive:
                continue
            involves_giant = self.kind == "giant" or enemy.kind == "giant"
            if enemy.is_flying and not involves_giant:
                continue
            gap = GIANT_BODY_GAP_PX if involves_giant else MIN_ENEMY_GAP_PX
            diff = self.x - enemy.x
            adiff = abs(diff)
            if adiff < gap:
                push_sign = 1.0 if diff >= 0.0 else -1.0
                overlap = gap - adiff
                step = min(overlap, self.speed * dt)
                updated_x = self.x + push_sign * step
                self.x = max(60.0, min(float(world_w - 60), updated_x))

    def _enforce_giant_solid_barrier(
        self,
        enemies: list["Fighter"],
        world_w: int,
    ) -> None:
        """Impide que cualquier enemigo atraviese al Gigante o quede encimado dentro de su cuerpo."""
        if self.kind == "giant":
            return
        for enemy in enemies:
            if not enemy.alive or enemy.kind != "giant":
                continue
            diff = self.x - enemy.x
            adiff = abs(diff)
            if adiff < GIANT_BODY_GAP_PX:
                ref_x = getattr(self, "_last_safe_x", self.x)
                if ref_x <= enemy.x - 0.5:
                    side = -1.0
                elif ref_x >= enemy.x + 0.5:
                    side = 1.0
                else:
                    side = 1.0 if diff >= 0.0 else -1.0
                self.x = max(
                    60.0,
                    min(float(world_w - 60), enemy.x + side * GIANT_BODY_GAP_PX),
                )

    def spawn_splatter(
        self,
        particles: list[SplatterParticle],
        stains: list[BloodPuddle],
        rng: random.Random,
        heavy: bool = False,
    ) -> None:
        alt_offset = ECLIPSO_FLIGHT_ALTITUDE_PX if self.is_flying else 0.0
        hit_y = float(self.ground_y - alt_offset - rng.randint(16, 44))

        count = rng.randint(24, 38) if heavy else rng.randint(10, 16)
        for _ in range(count):
            dark_blood = (
                rng.randint(78, 132),
                rng.randint(5, 15),
                rng.randint(8, 20),
            )
            angle = rng.uniform(-math.pi * 0.96, -math.pi * 0.04)
            speed = (
                rng.uniform(110.0, 320.0)
                if heavy
                else rng.uniform(75.0, 225.0)
            )
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            rad = rng.randint(2, 4) if heavy else rng.randint(2, 3)
            particles.append(
                SplatterParticle(self.x, hit_y, vx, vy, rad, dark_blood)
            )

        puddle_count = 8 if heavy else 3
        for _ in range(puddle_count):
            puddle_col = (
                rng.randint(68, 115),
                rng.randint(4, 12),
                rng.randint(6, 16),
            )
            sx = self.x + rng.uniform(-26.0, 26.0)
            rx = rng.randint(8, 16) if heavy else rng.randint(5, 11)
            ry = rng.randint(2, 4)
            stains.append(
                BloodPuddle(
                    sx, self.ground_y + rng.randint(1, 5), rx, ry, puddle_col
                )
            )
        if len(stains) > 1600:
            del stains[: len(stains) - 1600]

    def spawn_dismantle_pieces(
        self,
        pieces: list[LimbPiece],
        rng: random.Random,
    ) -> None:
        self.notify_death_sound()
        body_col = self.team_color
        steel_col = (222, 230, 242)
        heavy_steel_col = (188, 200, 218)
        trim_col = (112, 128, 152)
        wood_col = (142, 88, 42)
        hat_col = (52, 126, 68)
        hat_band_col = (36, 92, 48)
        alt_offset = ECLIPSO_FLIGHT_ALTITUDE_PX if self.is_flying else 0.0
        sy = float(self.ground_y) - alt_offset

        pieces.append(
            LimbPiece(
                "head",
                self.x + rng.uniform(-3.0, 3.0),
                sy - 41.0,
                rng.uniform(-130.0, 130.0),
                rng.uniform(-240.0, -120.0),
                rng.uniform(0.0, math.tau),
                rng.uniform(-9.0, 9.0),
                6.0,
                3,
                body_col,
            )
        )

        pieces.append(
            LimbPiece(
                "limb",
                self.x,
                sy - 23.0,
                rng.uniform(-95.0, 95.0),
                rng.uniform(-180.0, -70.0),
                math.pi * 0.5 + rng.uniform(-0.4, 0.4),
                rng.uniform(-7.0, 7.0),
                16.0,
                3,
                body_col,
            )
        )

        for _ in range(4):
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-6.0, 6.0),
                    sy - rng.uniform(12.0, 30.0),
                    rng.uniform(-165.0, 165.0),
                    rng.uniform(-220.0, -85.0),
                    rng.uniform(0.0, math.tau),
                    rng.uniform(-12.0, 12.0),
                    13.0,
                    3,
                    body_col,
                )
            )

        if self.kind == "eclipsor":
            wing_dark = (56, 60, 72)
            wing_edge = (34, 36, 44)
            for _ in range(2):
                pieces.append(
                    LimbPiece(
                        "wing",
                        self.x + rng.uniform(-5.0, 5.0),
                        sy - 30.0,
                        rng.uniform(-145.0, 145.0),
                        rng.uniform(-210.0, -85.0),
                        rng.uniform(-0.8, 0.8),
                        rng.uniform(-9.0, 9.0),
                        24.0,
                        10,
                        wing_dark,
                        trim_color=wing_edge,
                    )
                )
            pieces.append(
                LimbPiece(
                    "quiver",
                    self.x + rng.uniform(-6.0, 6.0),
                    sy - 28.0,
                    rng.uniform(-130.0, 130.0),
                    rng.uniform(-205.0, -90.0),
                    rng.uniform(-0.5, 0.5),
                    rng.uniform(-9.0, 9.0),
                    8.0,
                    7,
                    wood_col,
                    trim_color=steel_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-5.0, 5.0),
                    sy - 28.0,
                    rng.uniform(-140.0, 140.0),
                    rng.uniform(-210.0, -90.0),
                    rng.uniform(-1.0, 1.0),
                    rng.uniform(-11.0, 11.0),
                    18.0,
                    3,
                    wood_col,
                )
            )
        elif self.kind == "sword" and not self._is_subdito_unit():
            pieces.append(
                LimbPiece(
                    "helmet",
                    self.x + rng.uniform(-4.0, 4.0),
                    sy - 47.0,
                    rng.uniform(-145.0, 145.0),
                    rng.uniform(-245.0, -120.0),
                    rng.uniform(-0.6, 0.6),
                    rng.uniform(-11.0, 11.0),
                    14.0,
                    5,
                    steel_col,
                    trim_color=trim_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "armor",
                    self.x + rng.uniform(-4.0, 4.0),
                    sy - 25.0,
                    rng.uniform(-125.0, 125.0),
                    rng.uniform(-210.0, -85.0),
                    rng.uniform(-0.4, 0.4),
                    rng.uniform(-8.0, 8.0),
                    10.0,
                    5,
                    steel_col,
                    trim_color=trim_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-6.0, 6.0),
                    sy - 31.0,
                    rng.uniform(-140.0, 140.0),
                    rng.uniform(-215.0, -95.0),
                    rng.uniform(-0.8, 0.8),
                    rng.uniform(-10.0, 10.0),
                    8.0,
                    4,
                    steel_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-5.0, 5.0),
                    sy - 28.0,
                    rng.uniform(-150.0, 150.0),
                    rng.uniform(-230.0, -100.0),
                    rng.uniform(-1.0, 1.0),
                    rng.uniform(-14.0, 14.0),
                    18.0,
                    3,
                    steel_col,
                )
            )
        elif self.kind == "archidon":
            pieces.append(
                LimbPiece(
                    "hat",
                    self.x + rng.uniform(-4.0, 4.0),
                    sy - 47.0,
                    rng.uniform(-145.0, 145.0),
                    rng.uniform(-245.0, -120.0),
                    rng.uniform(-0.6, 0.6),
                    rng.uniform(-10.0, 10.0),
                    22.0,
                    5,
                    hat_col,
                    trim_color=hat_band_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "quiver",
                    self.x + rng.uniform(-6.0, 6.0),
                    sy - 28.0,
                    rng.uniform(-130.0, 130.0),
                    rng.uniform(-205.0, -90.0),
                    rng.uniform(-0.5, 0.5),
                    rng.uniform(-9.0, 9.0),
                    8.0,
                    7,
                    wood_col,
                    trim_color=steel_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-5.0, 5.0),
                    sy - 28.0,
                    rng.uniform(-140.0, 140.0),
                    rng.uniform(-210.0, -90.0),
                    rng.uniform(-1.0, 1.0),
                    rng.uniform(-11.0, 11.0),
                    18.0,
                    3,
                    wood_col,
                )
            )
        elif self.kind == "lanzatonio":
            pieces.append(
                LimbPiece(
                    "helmet",
                    self.x + rng.uniform(-4.0, 4.0),
                    sy - 48.0,
                    rng.uniform(-140.0, 140.0),
                    rng.uniform(-240.0, -115.0),
                    rng.uniform(-0.6, 0.6),
                    rng.uniform(-10.0, 10.0),
                    16.0,
                    6,
                    heavy_steel_col,
                    trim_color=trim_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "armor",
                    self.x + rng.uniform(-4.0, 4.0),
                    sy - 25.0,
                    rng.uniform(-120.0, 120.0),
                    rng.uniform(-205.0, -85.0),
                    rng.uniform(-0.4, 0.4),
                    rng.uniform(-8.0, 8.0),
                    12.0,
                    6,
                    heavy_steel_col,
                    trim_color=trim_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "shield",
                    self.x + rng.uniform(-7.0, 7.0),
                    sy - 20.0,
                    rng.uniform(-135.0, 135.0),
                    rng.uniform(-210.0, -90.0),
                    rng.uniform(-0.35, 0.35),
                    rng.uniform(-6.0, 6.0),
                    16.0,
                    14,
                    heavy_steel_col,
                    trim_color=trim_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-6.0, 6.0),
                    sy - 31.0,
                    rng.uniform(-145.0, 145.0),
                    rng.uniform(-220.0, -95.0),
                    rng.uniform(-0.8, 0.8),
                    rng.uniform(-10.0, 10.0),
                    9.0,
                    4,
                    heavy_steel_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "spear_tip",
                    self.x + rng.uniform(-6.0, 6.0),
                    sy - 28.0,
                    rng.uniform(-155.0, 155.0),
                    rng.uniform(-225.0, -95.0),
                    rng.uniform(-0.8, 0.8),
                    rng.uniform(-10.0, 10.0),
                    28.0,
                    3,
                    wood_col,
                )
            )
        elif self.kind == "ninja":
            pieces.append(
                LimbPiece(
                    "hat",
                    self.x + rng.uniform(-4.0, 4.0),
                    sy - 45.0,
                    rng.uniform(-150.0, 150.0),
                    rng.uniform(-245.0, -120.0),
                    rng.uniform(-0.7, 0.7),
                    rng.uniform(-12.0, 12.0),
                    22.0,
                    3,
                    (28, 30, 38),
                    trim_color=self.team_color,
                )
            )
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-5.0, 5.0),
                    sy - 30.0,
                    rng.uniform(-155.0, 155.0),
                    rng.uniform(-225.0, -100.0),
                    rng.uniform(-1.0, 1.0),
                    rng.uniform(-13.0, 13.0),
                    27.0,
                    2,
                    wood_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-5.0, 5.0),
                    sy - 27.0,
                    rng.uniform(-160.0, 160.0),
                    rng.uniform(-215.0, -95.0),
                    rng.uniform(-1.0, 1.0),
                    rng.uniform(-14.0, 14.0),
                    21.0,
                    2,
                    steel_col,
                )
            )
        elif self.kind == "magikill":
            hat_dark = (76, 54, 38)
            gold_col = (238, 174, 42)
            staff_col = (44, 46, 56)

            pieces.append(
                LimbPiece(
                    "hat",
                    self.x + rng.uniform(-4.0, 4.0),
                    sy - 48.0,
                    rng.uniform(-145.0, 145.0),
                    rng.uniform(-240.0, -115.0),
                    rng.uniform(-0.6, 0.6),
                    rng.uniform(-10.0, 10.0),
                    24.0,
                    8,
                    hat_dark,
                    trim_color=gold_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-5.0, 5.0),
                    sy - 28.0,
                    rng.uniform(-150.0, 150.0),
                    rng.uniform(-220.0, -95.0),
                    rng.uniform(-0.9, 0.9),
                    rng.uniform(-11.0, 11.0),
                    34.0,
                    3,
                    staff_col,
                )
            )
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-4.0, 4.0),
                    sy - 44.0,
                    rng.uniform(-130.0, 130.0),
                    rng.uniform(-230.0, -110.0),
                    rng.uniform(-0.7, 0.7),
                    rng.uniform(-10.0, 10.0),
                    8.0,
                    8,
                    gold_col,
                )
            )
        elif self.kind == "giant":
            club_dark = (26, 28, 36)
            spike_light = (210, 216, 228)
            pieces.append(
                LimbPiece(
                    "club",
                    self.x + rng.uniform(-6.0, 6.0),
                    sy - 46.0,
                    rng.uniform(-150.0, 150.0),
                    rng.uniform(-235.0, -105.0),
                    rng.uniform(-0.8, 0.8),
                    rng.uniform(-10.0, 10.0),
                    34.0,
                    8,
                    club_dark,
                    trim_color=spike_light,
                )
            )
            pieces.append(
                LimbPiece(
                    "limb",
                    self.x + rng.uniform(-5.0, 5.0),
                    sy - 34.0,
                    rng.uniform(-135.0, 135.0),
                    rng.uniform(-210.0, -90.0),
                    rng.uniform(-0.9, 0.9),
                    rng.uniform(-10.0, 10.0),
                    24.0,
                    5,
                    body_col,
                )
            )
        elif self.kind == "juggerknight":
            armor_dark = (30, 32, 42)
            edge_light = (188, 194, 210)
            axe_black = (16, 18, 24)

            pieces.append(
                LimbPiece(
                    "helmet",
                    self.x + rng.uniform(-4.0, 4.0),
                    sy - 46.0,
                    rng.uniform(-145.0, 145.0),
                    rng.uniform(-245.0, -120.0),
                    rng.uniform(-0.6, 0.6),
                    rng.uniform(-11.0, 11.0),
                    18.0,
                    6,
                    armor_dark,
                    trim_color=self.team_color,
                )
            )
            pieces.append(
                LimbPiece(
                    "shield",
                    self.x + rng.uniform(-7.0, 7.0),
                    sy - 24.0,
                    rng.uniform(-150.0, 150.0),
                    rng.uniform(-220.0, -95.0),
                    rng.uniform(-0.45, 0.45),
                    rng.uniform(-8.0, 8.0),
                    20.0,
                    16,
                    armor_dark,
                    trim_color=edge_light,
                )
            )
            pieces.append(
                LimbPiece(
                    "axe",
                    self.x + rng.uniform(-6.0, 6.0),
                    sy - 30.0,
                    rng.uniform(-165.0, 165.0),
                    rng.uniform(-235.0, -105.0),
                    rng.uniform(-1.0, 1.0),
                    rng.uniform(-13.0, 13.0),
                    22.0,
                    3,
                    axe_black,
                    trim_color=edge_light,
                )
            )
            pieces.append(
                LimbPiece(
                    "armor",
                    self.x + rng.uniform(-5.0, 5.0),
                    sy - 25.0,
                    rng.uniform(-125.0, 125.0),
                    rng.uniform(-205.0, -85.0),
                    rng.uniform(-0.4, 0.4),
                    rng.uniform(-8.0, 8.0),
                    14.0,
                    6,
                    armor_dark,
                    trim_color=self.team_color,
                )
            )

        if len(pieces) > 900:
            del pieces[: len(pieces) - 900]

    def _compute_crowd_push(
        self,
        allies: list["Fighter"],
        enemies: list["Fighter"],
        target: "Fighter",
    ) -> float:
        if self.kind in ("archidon", "eclipsor", "magikill") or self.is_flying:
            return 0.0
        min_sep = 7.0
        push = 0.0
        for other in allies + enemies:
            if (
                other is self
                or not other.alive
                or other.kind in ("archidon", "eclipsor", "magikill")
                or other.is_flying
            ):
                continue
            dx = self.x - other.x
            adx = abs(dx)
            if 0.0 < adx < min_sep:
                strength = (min_sep - adx) / min_sep
                if other is target:
                    push += math.copysign(strength * 0.08, dx)
                else:
                    push += math.copysign(strength * 0.22, dx)
            elif adx == 0.0:
                push += 0.05 if (self.idx % 2 == 0) else -0.05
        return max(-0.35, min(0.35, push))

    def _update_pile_offset(
        self,
        dt: float,
        allies: list["Fighter"],
        enemies: list["Fighter"],
        dist_to_target: float,
    ) -> None:
        _ = (allies, enemies, dist_to_target)
        blend = min(1.0, dt * 16.0)
        self.pile_offset_y += (0.0 - self.pile_offset_y) * blend

    def _clamp_behind_allied_lanzatonios(
        self,
        next_x: float,
        allies: list["Fighter"],
    ) -> float:
        if self.kind != "sword" or self._is_subdito_unit():
            return next_x
        lanzatonios = [a for a in allies if a.alive and a.kind == "lanzatonio"]
        if not lanzatonios:
            return next_x
        buffer_px = 6.0
        if self.team == "A":
            front_lanz_x = max(a.x for a in lanzatonios)
            return min(next_x, front_lanz_x - buffer_px)
        front_lanz_x = min(a.x for a in lanzatonios)
        return max(next_x, front_lanz_x + buffer_px)

    def _clamp_ahead_of_allied_magikill(
        self,
        next_x: float,
        allies: list["Fighter"],
        world_w: int,
    ) -> float:
        """Hace que el súbdito avance y se posicione por delante de los Magikill aliados."""
        if (
            not self._is_subdito_unit()
            or not self.advance_ahead_of_magikill
            or self.is_flying
        ):
            return next_x
        magikills = [a for a in allies if a.alive and a._is_magikill_unit()]
        if not magikills:
            return next_x

        min_x = 60.0
        max_x = float(world_w - 60)
        lead_px = max(0.0, self.magikill_lead_px)
        if self.team == "A":
            front_mage_x = max(m.x for m in magikills)
            desired_x = min(max_x, front_mage_x + lead_px)
            return max(next_x, desired_x)
        front_mage_x = min(m.x for m in magikills)
        desired_x = max(min_x, front_mage_x - lead_px)
        return min(next_x, desired_x)

    def _play_attack_sound(self) -> None:
        if self.kind == "sword":
            if self.last_attack_was_leap:
                play_leap_attack_sound()
            else:
                play_sword_clash_sound()
        elif self.kind == "lanzatonio":
            play_spear_thrust_sound()
        elif self.kind == "ninja":
            play_ninja_slash_sound()
            if self.last_attack_was_crit:
                play_crit_hit_sound()
        elif self.kind == "juggerknight":
            play_jugger_hit_sound()
            if self.last_attack_was_crit:
                play_crit_hit_sound()
        elif self.kind == "giant":
            play_giant_slam_sound()

    def update(
        self,
        dt: float,
        allies: list["Fighter"],
        enemies: list["Fighter"],
        world_w: int,
        particles: list[SplatterParticle],
        stains: list[BloodPuddle],
        pieces: list[LimbPiece],
        arrows: list[ArrowProjectile],
        popups: list[DamagePopup],
        rng: random.Random,
        shurikens: list[ShurikenProjectile] | None = None,
        trails: list[ChargeTrail] | None = None,
        dust: list[ImpactDust] | None = None,
        explosions: list[MagicExplosion] | None = None,
    ) -> None:
        self._last_safe_x = self.x
        self.vx = 0.0
        self.vy = self._current_vertical_velocity()

        if not self.alive:
            if (
                self.kind == "magikill"
                and not self.death_explosion_triggered
            ):
                self.death_explosion_triggered = True
                live_enemies_on_death = [e for e in enemies if e.alive]
                death_y = (
                    float(self.ground_y - ECLIPSO_FLIGHT_ALTITUDE_PX - 24.0)
                    if self.is_flying
                    else float(self.ground_y - 24.0)
                )
                self._trigger_magikill_explosion(
                    self.x,
                    death_y,
                    live_enemies_on_death,
                    particles,
                    stains,
                    pieces,
                    popups,
                    dust,
                    rng,
                    explosions=explosions,
                    world_w=world_w,
                    is_kamikaze=True,
                    base_damage_override=self.death_explosion_damage,
                )
            if not self.death_splattered:
                self.death_splattered = True
                self.notify_death_sound()
                self.spawn_splatter(particles, stains, rng, heavy=True)
                self.spawn_dismantle_pieces(pieces, rng)
            return

        self.update_stun_cycle(dt)
        self.atk_timer = max(0.0, self.atk_timer - dt)
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.leap_timer = max(0.0, self.leap_timer - dt)

        if self.is_flying:
            self.walk_phase += dt * (self.speed * 0.14)

        if self.is_stunned:
            self.is_charging = False
            self.charge_trail_timer = 0.0
            self.vx = 0.0
            self.vy = 0.0
            self._update_pile_offset(dt, allies, enemies, 0.0)
            return

        self._update_ninja_shuriken_ammo(dt)

        if self.kind == "magikill":
            self._update_magikill_summon(
                dt, allies, enemies, world_w, popups, rng
            )

        live_enemies = [e for e in enemies if e.alive]
        if not live_enemies:
            self.is_charging = False
            self.charge_trail_timer = 0.0
            return

        allow_shuriken = (
            self.kind == "ninja"
            and shurikens is not None
            and self.shurikens_remaining > 0
        )
        targetable_enemies = self._filter_targetable_enemies(
            live_enemies, allow_ranged_shuriken=allow_shuriken
        )
        if not targetable_enemies:
            self.is_charging = False
            self.charge_trail_timer = 0.0
            self._update_pile_offset(dt, allies, enemies, 0.0)
            return

        target = min(targetable_enemies, key=lambda e: abs(e.x - self.x))
        dist = abs(target.x - self.x)
        direction = 1.0 if target.x >= self.x else -1.0
        self._update_jugger_charge_state(dt, dist, rng)

        if self.kind == "juggerknight" and self.is_charging:
            self.charge_trail_timer -= dt
            if trails is not None and self.charge_trail_timer <= 0.0:
                self.charge_trail_timer = JUGGER_CHARGE_TRAIL_INTERVAL
                self.spawn_charge_trail(trails, direction, rng)

        effective_speed = (
            self.speed * self.charge_speed_mult
            if (self.kind == "juggerknight" and self.is_charging)
            else self.speed
        )
        crowd_push = self._compute_crowd_push(allies, enemies, target)
        self._update_pile_offset(dt, allies, enemies, dist)

        in_normal_attack_range = dist <= self.attack_range
        must_use_shuriken = (
            self.kind == "ninja"
            and target.is_flying
            and self.shurikens_remaining > 0
        )
        can_throw_shuriken = (
            self.kind == "ninja"
            and shurikens is not None
            and self.shurikens_remaining > 0
            and dist <= self.ranged_range
            and (target.is_flying or not in_normal_attack_range)
        )

        target_y = (
            float(target.ground_y - ECLIPSO_FLIGHT_ALTITUDE_PX - 24.0)
            if target.is_flying
            else float(target.ground_y - 24.0)
        )
        origin_x = self.x + direction * 11.0
        origin_y = (
            float(self.ground_y - ECLIPSO_FLIGHT_ALTITUDE_PX - 28.0)
            if self.is_flying
            else float(self.ground_y - 29.0)
        )

        if can_throw_shuriken:
            move_vx = direction * (effective_speed * 0.65) + crowd_push * (
                effective_speed * 0.25
            )
            prev_x = self.x
            next_x = max(60.0, min(float(world_w - 60), self.x + move_vx * dt))
            next_x = self._clamp_behind_allied_lanzatonios(next_x, allies)
            next_x = self._clamp_ahead_of_allied_magikill(
                next_x, allies, world_w
            )
            self.x = self._prevent_enemy_pass_through(next_x, live_enemies)
            if dt > 0.0:
                self.vx = (self.x - prev_x) / dt
            if abs(self.x - prev_x) > 0.05:
                self.walk_phase += dt * (effective_speed * 0.14)

            if self.atk_timer <= 0.0 and self.shurikens_remaining > 0:
                self.atk_timer = self.cooldown
                self.shurikens_remaining -= 1
                if self.shurikens_remaining <= 0:
                    self.shurikens_remaining = 0
                    self.shuriken_reload_timer = self.shuriken_reload_duration
                shuriken_dmg = self.compute_damage_against(
                    target,
                    rng,
                    damage_mult=self.shuriken_damage_mult,
                )
                if self.last_attack_was_crit:
                    play_crit_hit_sound()
                play_shuriken_throw_sound()
                aim_x, aim_y = predict_aim_point(
                    origin_x,
                    origin_y,
                    target.x,
                    target_y,
                    target.vx,
                    target.vy,
                    SHURIKEN_PROJECTILE_SPEED,
                    lead_factor=0.75,
                    max_lead_time=0.60,
                )
                shurikens.append(
                    ShurikenProjectile(
                        origin_x,
                        origin_y,
                        aim_x,
                        aim_y,
                        shuriken_dmg,
                        self.team,
                        is_crit=self.last_attack_was_crit,
                        intended_target=target,
                    )
                )
        elif must_use_shuriken or dist > self.attack_range:
            move_vx = direction * effective_speed + crowd_push * (
                effective_speed * 0.25
            )
            prev_x = self.x
            next_x = self.x + move_vx * dt
            next_x = max(60.0, min(float(world_w - 60), next_x))
            next_x = self._clamp_behind_allied_lanzatonios(next_x, allies)
            next_x = self._clamp_ahead_of_allied_magikill(
                next_x, allies, world_w
            )
            self.x = self._prevent_enemy_pass_through(next_x, live_enemies)
            if dt > 0.0:
                self.vx = (self.x - prev_x) / dt
            if abs(self.x - prev_x) > 0.05:
                self.walk_phase += dt * (effective_speed * 0.14)
        else:
            if self._is_subdito_unit():
                prev_x = self.x
                ahead_x = self._clamp_ahead_of_allied_magikill(
                    self.x, allies, world_w
                )
                ahead_x = self._prevent_enemy_pass_through(ahead_x, live_enemies)
                if abs(ahead_x - self.x) > 1e-4:
                    self.x = ahead_x
                    if dt > 0.0:
                        self.vx = (self.x - prev_x) / dt
                    self.walk_phase += dt * (effective_speed * 0.14)

            if not (self.kind == "ninja" and target.is_flying):
                if (
                    not self.is_flying
                    and self.kind not in ("archidon", "magikill")
                    and abs(crowd_push) > 0.05
                ):
                    prev_x = self.x
                    adjusted_x = self.x + crowd_push * (effective_speed * 0.20) * dt
                    adjusted_x = max(60.0, min(float(world_w - 60), adjusted_x))
                    adjusted_x = self._clamp_behind_allied_lanzatonios(
                        adjusted_x, allies
                    )
                    adjusted_x = self._clamp_ahead_of_allied_magikill(
                        adjusted_x, allies, world_w
                    )
                    adjusted_x = self._prevent_enemy_pass_through(
                        adjusted_x, live_enemies
                    )
                    if (
                        abs(target.x - adjusted_x) <= self.attack_range
                        or self._is_subdito_unit()
                    ):
                        self.x = adjusted_x
                        if dt > 0.0:
                            self.vx = (self.x - prev_x) / dt

                triggered_charge_hit = (
                    self.kind == "juggerknight" and self.is_charging
                )
                if triggered_charge_hit or self.atk_timer <= 0.0:
                    self.atk_timer = self.cooldown
                    if self.kind == "magikill":
                        self._trigger_magikill_explosion(
                            target.x,
                            target_y,
                            live_enemies,
                            particles,
                            stains,
                            pieces,
                            popups,
                            dust,
                            rng,
                            explosions=explosions,
                            world_w=world_w,
                        )
                    elif self.kind == "giant":
                        self._perform_giant_area_slam(
                            target,
                            live_enemies,
                            direction,
                            world_w,
                            particles,
                            stains,
                            pieces,
                            popups,
                            dust,
                            rng,
                        )
                    else:
                        dmg = self.compute_damage_against(target, rng)
                        if triggered_charge_hit:
                            self.is_charging = False
                            self.charge_timer = 0.0
                            self.charge_trail_timer = 0.0
                        if self.kind in ("archidon", "eclipsor"):
                            bow_origin_x = self.x + direction * 12.0
                            aim_x, aim_y = predict_aim_point(
                                bow_origin_x,
                                origin_y,
                                target.x,
                                target_y,
                                target.vx,
                                target.vy,
                                ARROW_PROJECTILE_SPEED,
                                lead_factor=0.78,
                                max_lead_time=0.80,
                            )
                            arrows.append(
                                ArrowProjectile(
                                    bow_origin_x,
                                    origin_y,
                                    aim_x,
                                    aim_y,
                                    dmg,
                                    self.team,
                                    target,
                                )
                            )
                        else:
                            self._play_attack_sound()
                            if self.last_attack_was_charge:
                                self.spawn_charge_impact_dust(
                                    dust, target.x, direction, rng
                                )

                            if target.try_global_block(self.kind, rng):
                                play_shield_block_sound()
                                target.hit_flash = 0.08
                                popups.append(
                                    DamagePopup(
                                        target.x + rng.uniform(-5.0, 5.0),
                                        float(target.ground_y - 46.0),
                                        "BLOQUEO!",
                                        BLOCK_POPUP_COLOR,
                                        vx=rng.uniform(-24.0, 24.0),
                                        vy=-rng.uniform(75.0, 105.0),
                                    )
                                )
                            else:
                                dmg_taken = min(target.hp, dmg)
                                target.hp = max(0, target.hp - dmg)
                                target.hit_flash = 0.14
                                if self.last_attack_was_leap:
                                    popup_txt = f"SALTO -{dmg_taken}!"
                                    popup_col = LEAP_POPUP_COLOR
                                    is_crit = False
                                elif (
                                    self.last_attack_was_charge
                                    and self.last_attack_was_crit
                                ):
                                    popup_txt = f"EMBESTIDA CRIT -{dmg_taken}!"
                                    popup_col = CRIT_POPUP_COLOR
                                    is_crit = True
                                elif self.last_attack_was_charge:
                                    popup_txt = f"EMBESTIDA -{dmg_taken}!"
                                    popup_col = CHARGE_POPUP_COLOR
                                    is_crit = False
                                elif self.last_attack_was_crit:
                                    popup_txt = f"CRIT -{dmg_taken}!"
                                    popup_col = CRIT_POPUP_COLOR
                                    is_crit = True
                                else:
                                    popup_txt = f"-{dmg_taken}"
                                    popup_col = target.team_color
                                    is_crit = False
                                self._apply_jugger_knockback(
                                    target,
                                    direction,
                                    world_w,
                                    is_crit=is_crit,
                                    is_charge=self.last_attack_was_charge,
                                    blockers=live_enemies,
                                )
                                stun_applied = False
                                if self.last_attack_was_charge and target.alive:
                                    stun_applied = target.try_apply_stun(
                                        duration=self.charge_stun_duration,
                                        immunity_duration=target.stun_immunity_duration,
                                    )
                                target_alt_offset = (
                                    ECLIPSO_FLIGHT_ALTITUDE_PX
                                    if target.is_flying
                                    else 0.0
                                )
                                popups.append(
                                    DamagePopup(
                                        target.x + rng.uniform(-6.0, 6.0),
                                        float(
                                            target.ground_y - target_alt_offset - 44.0
                                        ),
                                        popup_txt,
                                        popup_col,
                                        vx=rng.uniform(-42.0, 42.0),
                                        vy=-rng.uniform(85.0, 135.0),
                                        is_crit=is_crit or self.last_attack_was_charge,
                                    )
                                )
                                if stun_applied:
                                    popups.append(
                                        DamagePopup(
                                            target.x + rng.uniform(-5.0, 5.0),
                                            float(
                                                target.ground_y
                                                - target_alt_offset
                                                - 58.0
                                            ),
                                            "ATURDIDO!",
                                            STUN_POPUP_COLOR,
                                            vx=rng.uniform(-18.0, 18.0),
                                            vy=-rng.uniform(65.0, 90.0),
                                        )
                                    )
                                died = not target.alive
                                if died:
                                    target.notify_death_sound()
                                target.spawn_splatter(
                                    particles, stains, rng, heavy=died
                                )
                                if died and not target.death_splattered:
                                    target.death_splattered = True
                                    target.spawn_dismantle_pieces(pieces, rng)

        if not self.is_flying and self.kind != "archidon":
            pre_sep_x = self.x
            self._separate_overlapping_enemies(dt, live_enemies, world_w)
            if dt > 0.0 and abs(self.x - pre_sep_x) > 1e-6:
                self.vx = (self.x - pre_sep_x) / dt

        pre_barrier_x = self.x
        self._enforce_giant_solid_barrier(live_enemies, world_w)
        if dt > 0.0 and abs(self.x - pre_barrier_x) > 1e-6:
            self.vx = (self.x - pre_barrier_x) / dt

    def draw(
        self,
        screen: pygame.Surface,
        cam_x: float,
        font_small: pygame.font.Font,
    ) -> None:
        if not self.alive:
            return
        leap_offset = 0.0
        if self.leap_timer > 0.0 and self.leap_duration > 0.0:
            progress = 1.0 - (self.leap_timer / self.leap_duration)
            leap_offset = math.sin(progress * math.pi) * self.leap_height
        effective_ground_y = int(
            round(self.ground_y - leap_offset + self.pile_offset_y)
        )
        draw_fighter_visual(
            screen,
            cam_x,
            font_small,
            kind=self.kind,
            team=self.team,
            team_color=self.team_color,
            x=self.x,
            ground_y=effective_ground_y,
            hp=self.hp,
            max_hp=self.max_hp,
            walk_phase=self.walk_phase,
            atk_timer=self.atk_timer,
            cooldown=self.cooldown,
            hit_flash=self.hit_flash,
            scale=self.visual_scale,
            is_subdito=self.is_subdito,
        )
        flight_lift = ECLIPSO_FLIGHT_ALTITUDE_PX if self.is_flying else 0.0
        if self.kind == "ninja":
            _draw_ninja_ammo_overlay(
                screen,
                screen_x=int(round(self.x - cam_x)),
                top_ref_y=int(round(effective_ground_y - flight_lift - 76)),
                shurikens_remaining=self.shurikens_remaining,
                max_shurikens=self.max_shurikens,
                reload_timer=self.shuriken_reload_timer,
                reload_duration=self.shuriken_reload_duration,
            )
        if self.is_stunned:
            _draw_stun_stars_overlay(
                screen,
                screen_x=self.x - cam_x,
                head_y=float(effective_ground_y - flight_lift - 44),
                stun_timer=self.stun_timer,
            )