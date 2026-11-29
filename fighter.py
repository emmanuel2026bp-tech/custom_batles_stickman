import math
import random
from typing import TYPE_CHECKING

from combat_effects import (
    ArrowProjectile,
    BloodPuddle,
    DamagePopup,
    LimbPiece,
    ShurikenProjectile,
    SplatterParticle,
)
from game_config import TEAM_COLORS, UNIT_STATS
from sound_effects import (
    play_crit_hit_sound,
    play_leap_attack_sound,
    play_ninja_dodge_sound,
    play_ninja_slash_sound,
    play_shuriken_throw_sound,
    play_spear_thrust_sound,
    play_sword_clash_sound,
    play_unit_death_sound,
)
from unit_visuals import draw_fighter_visual

if TYPE_CHECKING:
    import pygame

LEAP_POPUP_COLOR: tuple[int, int, int] = (255, 140, 24)
CRIT_POPUP_COLOR: tuple[int, int, int] = (255, 132, 20)
DODGE_POPUP_COLOR: tuple[int, int, int] = (140, 235, 255)
JUGGER_KNOCKBACK_PX: float = 14.0
JUGGER_CRIT_KNOCKBACK_MULT: float = 1.30
JUGGER_HEAVY_TARGET_MULT: float = 0.55


class Fighter:
    def __init__(
        self, kind: str, team: str, x: float, ground_y: int, idx: int
    ):
        cfg = UNIT_STATS.get(kind, UNIT_STATS["sword"])
        self.kind = kind
        self.team = team
        self.x = x
        self.ground_y = ground_y
        self.idx = idx
        self.max_hp = int(cfg["hp"])
        self.hp = self.max_hp
        self.atk = int(cfg["atk"])
        self.attack_range = float(cfg["range"])
        self.ranged_range = float(cfg.get("ranged_range", 0.0))
        self.shuriken_damage_mult = float(cfg.get("shuriken_damage_mult", 0.50))
        self.speed = float(cfg["speed"])
        self.cooldown = float(cfg["cooldown"])
        self.arrow_block_chance = float(cfg.get("arrow_block_chance", 0.0))
        self.leap_attack_chance = float(cfg.get("leap_attack_chance", 0.20))
        self.leap_damage_mult = float(cfg.get("leap_damage_mult", 1.40))
        self.crit_chance = float(cfg.get("crit_chance", 0.0))
        self.crit_damage_mult = float(cfg.get("crit_damage_mult", 1.25))
        self.ninja_dodge_chance = (
            self.arrow_block_chance if kind == "ninja" else 0.0
        )
        self.color: tuple[int, int, int] = cfg["color"]
        self.team_color: tuple[int, int, int] = TEAM_COLORS.get(
            team, (255, 214, 54)
        )
        self.vs_mult: dict[str, float] = dict(cfg.get("vs_mult", {}))
        self.atk_timer = 0.0
        self.hit_flash = 0.0
        self.walk_phase = float(idx) * 0.7
        self.death_splattered = False
        self.death_sound_played = False
        self.leap_timer = 0.0
        self.leap_duration = 0.28
        self.leap_height = 18.0
        self.pile_offset_y = 0.0
        self.last_attack_was_leap = False
        self.last_attack_was_crit = False

    @property
    def alive(self) -> bool:
        return self.hp > 0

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

    def compute_damage_against(
        self,
        target: "Fighter",
        rng: random.Random | None = None,
        damage_mult: float = 1.0,
    ) -> int:
        mult = self.vs_mult.get(target.kind, 1.0)
        leap_mult = 1.0
        crit_mult = 1.0
        self.last_attack_was_leap = False
        self.last_attack_was_crit = False
        roll_rng = rng if rng is not None else random

        if self.kind == "sword" and self.leap_attack_chance > 0.0:
            if roll_rng.random() < self.leap_attack_chance:
                leap_mult = self.leap_damage_mult
                self.last_attack_was_leap = True
                self.leap_timer = self.leap_duration

        if self.kind in ("ninja", "juggerknight") and self.crit_chance > 0.0:
            if roll_rng.random() < self.crit_chance:
                crit_mult = self.crit_damage_mult
                self.last_attack_was_crit = True

        return max(
            1,
            int(round(self.atk * mult * leap_mult * crit_mult * damage_mult)),
        )

    def try_block_arrow_from_kind(
        self, attacker_kind: str, rng: random.Random
    ) -> bool:
        if attacker_kind != "archidon" or self.arrow_block_chance <= 0.0:
            return False
        return rng.random() < self.arrow_block_chance

    def _apply_jugger_knockback(
        self,
        target: "Fighter",
        push_dir: float,
        world_w: int,
        is_crit: bool = False,
    ) -> None:
        if self.kind != "juggerknight" or not target.alive:
            return
        kb = JUGGER_KNOCKBACK_PX * (
            JUGGER_CRIT_KNOCKBACK_MULT if is_crit else 1.0
        )
        target_cfg = UNIT_STATS.get(target.kind, {})
        if target_cfg.get("weight") == "pesado":
            kb *= JUGGER_HEAVY_TARGET_MULT
        min_x = 60.0
        max_x = float(world_w - 60)
        target.x = max(min_x, min(max_x, target.x + push_dir * kb))

    def spawn_splatter(
        self,
        particles: list[SplatterParticle],
        stains: list[BloodPuddle],
        rng: random.Random,
        heavy: bool = False,
    ) -> None:
        hit_y = float(self.ground_y - rng.randint(16, 44))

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
        sy = float(self.ground_y)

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

        if self.kind == "sword":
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
                    rng.uniform(-210.0, -90.0),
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

        if len(pieces) > 900:
            del pieces[: len(pieces) - 900]

    def _compute_crowd_push(
        self,
        allies: list["Fighter"],
        enemies: list["Fighter"],
        target: "Fighter",
    ) -> float:
        if self.kind == "archidon":
            return 0.0
        min_sep = 7.0
        push = 0.0
        for other in allies + enemies:
            if other is self or not other.alive or other.kind == "archidon":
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
        if self.kind != "sword":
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
            play_sword_clash_sound()
            if self.last_attack_was_crit:
                play_crit_hit_sound()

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
    ) -> None:
        if not self.alive:
            if not self.death_splattered:
                self.death_splattered = True
                self.notify_death_sound()
                self.spawn_splatter(particles, stains, rng, heavy=True)
                self.spawn_dismantle_pieces(pieces, rng)
            return

        self.atk_timer = max(0.0, self.atk_timer - dt)
        self.hit_flash = max(0.0, self.hit_flash - dt)
        self.leap_timer = max(0.0, self.leap_timer - dt)

        live_enemies = [e for e in enemies if e.alive]
        if not live_enemies:
            return

        target = min(live_enemies, key=lambda e: abs(e.x - self.x))
        dist = abs(target.x - self.x)
        direction = 1.0 if target.x >= self.x else -1.0
        crowd_push = self._compute_crowd_push(allies, enemies, target)
        self._update_pile_offset(dt, allies, enemies, dist)

        can_throw_shuriken = (
            self.kind == "ninja"
            and shurikens is not None
            and self.attack_range < dist <= self.ranged_range
        )

        if can_throw_shuriken:
            move_vx = direction * (self.speed * 0.65) + crowd_push * (
                self.speed * 0.25
            )
            prev_x = self.x
            next_x = max(60.0, min(float(world_w - 60), self.x + move_vx * dt))
            self.x = self._clamp_behind_allied_lanzatonios(next_x, allies)
            if abs(self.x - prev_x) > 0.05:
                self.walk_phase += dt * (self.speed * 0.14)

            if self.atk_timer <= 0.0:
                self.atk_timer = self.cooldown
                shuriken_dmg = self.compute_damage_against(
                    target, rng, damage_mult=self.shuriken_damage_mult
                )
                if self.last_attack_was_crit:
                    play_crit_hit_sound()
                play_shuriken_throw_sound()
                shurikens.append(
                    ShurikenProjectile(
                        self.x + direction * 11.0,
                        float(self.ground_y - 29.0),
                        target.x,
                        float(self.ground_y - 24.0),
                        shuriken_dmg,
                        self.team,
                        is_crit=self.last_attack_was_crit,
                        intended_target=target,
                    )
                )
        elif dist > self.attack_range:
            move_vx = direction * self.speed + crowd_push * (self.speed * 0.25)
            prev_x = self.x
            next_x = self.x + move_vx * dt
            next_x = max(60.0, min(float(world_w - 60), next_x))
            self.x = self._clamp_behind_allied_lanzatonios(next_x, allies)
            if abs(self.x - prev_x) > 0.05:
                self.walk_phase += dt * (self.speed * 0.14)
        else:
            if self.kind != "archidon" and abs(crowd_push) > 0.05:
                adjusted_x = self.x + crowd_push * (self.speed * 0.20) * dt
                adjusted_x = max(60.0, min(float(world_w - 60), adjusted_x))
                adjusted_x = self._clamp_behind_allied_lanzatonios(
                    adjusted_x, allies
                )
                if abs(target.x - adjusted_x) <= self.attack_range:
                    self.x = adjusted_x
            if self.atk_timer <= 0.0:
                self.atk_timer = self.cooldown
                dmg = self.compute_damage_against(target, rng)
                if self.kind == "archidon":
                    arrows.append(
                        ArrowProjectile(
                            self.x + direction * 12.0,
                            float(self.ground_y - 31.0),
                            target.x,
                            float(self.ground_y - 24.0),
                            dmg,
                            self.team,
                            target,
                        )
                    )
                else:
                    self._play_attack_sound()

                    dmg_taken = min(target.hp, dmg)
                    target.hp = max(0, target.hp - dmg)
                    target.hit_flash = 0.14
                    if self.last_attack_was_leap:
                        popup_txt = f"SALTO -{dmg_taken}!"
                        popup_col = LEAP_POPUP_COLOR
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
                        target, direction, world_w, is_crit=is_crit
                    )
                    popups.append(
                        DamagePopup(
                            target.x + rng.uniform(-6.0, 6.0),
                            float(target.ground_y - 44.0),
                            popup_txt,
                            popup_col,
                            vx=rng.uniform(-42.0, 42.0),
                            vy=-rng.uniform(85.0, 135.0),
                            is_crit=is_crit,
                        )
                    )
                    died = not target.alive
                    if died:
                        target.notify_death_sound()
                    target.spawn_splatter(particles, stains, rng, heavy=died)
                    if died and not target.death_splattered:
                        target.death_splattered = True
                        target.spawn_dismantle_pieces(pieces, rng)

    def draw(
        self,
        screen: "pygame.Surface",
        cam_x: float,
        font_small: "pygame.font.Font",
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
        )




### `combat_effects_2.py`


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
            pygame.draw.rect(screen, (28, 32, 42), rect, border_radius=4)
            pygame.draw.rect(
                screen, self.trim_color, rect, width=2, border_radius=4
            )
            pygame.draw.rect(
                screen,
                (55, 118, 171),
                (sx - w // 2 + 2, sy - h + 2, w - 4, h // 2 - 1),
            )
            pygame.draw.rect(
                screen,
                (255, 212, 59),
                (sx - w // 2 + 2, sy - h // 2, w - 4, h // 2 - 2),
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

        mid_x = (prev_x + self.x) * 0.5
        mid_y = (prev_y + self.y) * 0.5

        for enemy in enemies:
            if not enemy.alive:
                continue
            hit_x = (
                abs(enemy.x - self.x) <= 15.0
                or abs(enemy.x - mid_x) <= 15.0
                or (min(prev_x, self.x) - 10.0 <= enemy.x <= max(prev_x, self.x) + 10.0)
            )
            top_y = enemy.ground_y - 48.0
            bot_y = enemy.ground_y + 5.0
            hit_y = (top_y <= self.y <= bot_y) or (top_y <= mid_y <= bot_y)

            if hit_x and hit_y:
                if enemy.try_block_arrow_from_kind("archidon", rng):
                    play_shield_block_sound()
                    self.active = False
                    enemy.hit_flash = 0.08
                    popups.append(
                        DamagePopup(
                            enemy.x + rng.uniform(-5.0, 5.0),
                            float(enemy.ground_y - 46.0),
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
                            float(enemy.ground_y - 46.0),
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
                        float(enemy.ground_y - 44.0),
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
            if abs(enemy.x - self.x) <= 15.0 and (enemy.ground_y - 46) <= self.y <= (
                enemy.ground_y + 4
            ):
                if hasattr(enemy, "try_ninja_dodge") and enemy.try_ninja_dodge(rng):
                    self.active = False
                    popups.append(
                        DamagePopup(
                            enemy.x + rng.uniform(-5.0, 5.0),
                            float(enemy.ground_y - 46.0),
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
                        float(enemy.ground_y - 44.0),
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
