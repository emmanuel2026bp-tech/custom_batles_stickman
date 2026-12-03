from __future__ import annotations

import math
import random
from typing import Callable

import pygame

_SOUND_ENABLED: bool = False
_SOUND_MUTED: bool = False
_CACHE: dict[str, pygame.mixer.Sound] = {}
_SFX_RNG: random.Random = random.Random()


def is_sound_muted() -> bool:
    return _SOUND_MUTED


def set_sound_muted(muted: bool) -> bool:
    global _SOUND_MUTED
    _SOUND_MUTED = bool(muted)
    try:
        if pygame.mixer.get_init():
            if _SOUND_MUTED:
                pygame.mixer.pause()
                pygame.mixer.fadeout(40)
            else:
                pygame.mixer.unpause()
    except Exception:
        pass
    return _SOUND_MUTED


def toggle_sound_muted() -> bool:
    return set_sound_muted(not _SOUND_MUTED)


def init_sound_effects(sample_rate: int = 22050) -> bool:
    global _SOUND_ENABLED, _CACHE
    _CACHE = {}
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.pre_init(
                frequency=sample_rate, size=-16, channels=1, buffer=512
            )
            pygame.mixer.init()
        _SOUND_ENABLED = pygame.mixer.get_init() is not None
    except Exception:
        _SOUND_ENABLED = False
    return _SOUND_ENABLED


def _ensure_mixer() -> tuple[bool, int, int]:
    global _SOUND_ENABLED
    if not _SOUND_ENABLED:
        init_sound_effects()
    info = pygame.mixer.get_init()
    if not info:
        return False, 22050, 1
    freq, _, channels = info
    return True, int(freq), max(1, int(channels))


def _build_custom_sound(
    duration: float,
    generator: Callable[[float, float], float],
    *,
    volume: float = 0.45,
    decay_rate: float = 6.0,
) -> pygame.mixer.Sound | None:
    """Genera un Sound en PCM de 16 bits a partir de `generator(t, pos)`."""
    ok, sample_rate, channels = _ensure_mixer()
    if not ok or duration <= 0.0:
        return None

    try:
        import array

        n_samples = max(1, int(sample_rate * duration))
        buf = array.array("h")
        for i in range(n_samples):
            pos = i / max(1, n_samples - 1)
            t = i / sample_rate
            raw_val = generator(t, pos)
            env = math.exp(-pos * decay_rate)
            val = max(-0.95, min(0.95, raw_val * env * volume))
            s_val = int(val * 32767.0)
            for _ in range(channels):
                buf.append(s_val)
        return pygame.mixer.Sound(buffer=buf.tobytes())
    except Exception:
        return None


def _get_or_create(
    key: str,
    duration: float,
    generator: Callable[[float, float], float],
    *,
    volume: float = 0.45,
    decay_rate: float = 6.0,
) -> pygame.mixer.Sound | None:
    if key in _CACHE:
        return _CACHE[key]
    snd = _build_custom_sound(
        duration, generator, volume=volume, decay_rate=decay_rate
    )
    if snd is not None:
        _CACHE[key] = snd
    return snd


def _play_cached(
    key: str,
    duration: float,
    generator: Callable[[float, float], float],
    *,
    volume: float = 0.45,
    decay_rate: float = 6.0,
) -> None:
    if _SOUND_MUTED:
        return
    snd = _get_or_create(
        key, duration, generator, volume=volume, decay_rate=decay_rate
    )
    if snd is not None:
        try:
            snd.play()
        except Exception:
            pass


def _play_sound_obj(snd: pygame.mixer.Sound | None) -> None:
    if _SOUND_MUTED or snd is None:
        return
    try:
        snd.play()
    except Exception:
        pass


def play_arrow_impact_sound() -> None:
    """Golpe de flecha de tono medio-claro (ni muy grave ni muy agudo)."""
    if _SOUND_MUTED:
        return
    pitch_shift = _SFX_RNG.uniform(0.93, 1.08)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 360.0 * pitch_shift
        f1 = 145.0 * pitch_shift
        phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.20) * (t * t))
        body = math.sin(phase) * 0.74
        snap = (
            math.sin(2.0 * math.pi * (680.0 * pitch_shift) * t)
            * math.exp(-t * 42.0)
            * 0.36
        )
        thump = math.sin(2.0 * math.pi * (120.0 * pitch_shift) * t) * 0.25
        return math.tanh((body + snap + thump) * 1.25)

    snd = _build_custom_sound(0.10, _gen, volume=0.55, decay_rate=6.2)
    _play_sound_obj(snd)


def play_bow_draw_sound() -> None:
    """Sonido de disparo/tensión de arco de tono medio."""

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 290.0
        f1 = 195.0
        phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.16) * (t * t))
        return math.sin(phase) * 0.65 + math.sin(phase * 1.5) * 0.18

    _play_cached("bow_draw_mid", 0.08, _gen, volume=0.35, decay_rate=5.5)


def play_shield_block_sound() -> None:
    """Bloqueo con escudo."""

    def _gen(t: float, pos: float) -> float:
        _ = pos
        phase = 2.0 * math.pi * (175.0 * t - 42.0 * t * t)
        ring = math.sin(2.0 * math.pi * 410.0 * t) * math.exp(-t * 26.0) * 0.28
        return math.tanh(math.sin(phase) * 1.45 + ring)

    _play_cached("shield_block_mid", 0.10, _gen, volume=0.45, decay_rate=6.0)


def play_sword_clash_sound() -> None:
    """Golpe / choque de espada (unidad sword)."""
    if _SOUND_MUTED:
        return
    shift = _SFX_RNG.uniform(0.92, 1.12)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 510.0 * shift
        f1 = 205.0 * shift
        phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.16) * (t * t))
        edge = (
            math.sin(2.0 * math.pi * (920.0 * shift) * t)
            * math.exp(-t * 48.0)
            * 0.30
        )
        return math.tanh((math.sin(phase) * 0.72 + edge) * 1.2)

    snd = _build_custom_sound(0.09, _gen, volume=0.36, decay_rate=7.0)
    _play_sound_obj(snd)


def play_jugger_hit_sound() -> None:
    """Golpe grave y contundente de unidad juggerknight."""
    if _SOUND_MUTED:
        return
    shift = _SFX_RNG.uniform(0.90, 1.08)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 115.0 * shift
        f1 = 38.0 * shift
        sweep_phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.34) * (t * t))
        sub_boom = math.sin(2.0 * math.pi * (48.0 * shift) * t) * 0.90
        low_punch = math.sin(sweep_phase) * 0.92
        heavy_crunch = (
            math.sin(2.0 * math.pi * (165.0 * shift) * t)
            * math.exp(-t * 28.0)
            * 0.42
        )
        return math.tanh((sub_boom + low_punch + heavy_crunch) * 1.85)

    snd = _build_custom_sound(0.20, _gen, volume=0.95, decay_rate=3.8)
    if snd is not None:
        snd.set_volume(1.0)
    _play_sound_obj(snd)


def play_giant_slam_sound() -> None:
    """Golpe sísmico y muy grave del Gigante contra el suelo."""
    if _SOUND_MUTED:
        return
    shift = _SFX_RNG.uniform(0.88, 1.05)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 96.0 * shift
        f1 = 28.0 * shift
        sweep_phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.62) * (t * t))
        deep_sub = math.sin(2.0 * math.pi * (36.0 * shift) * t) * 0.96
        second_bass = math.sin(2.0 * math.pi * (54.0 * shift) * t) * 0.72
        sweep = math.sin(sweep_phase) * 0.92
        earth_thud = (
            math.sin(2.0 * math.pi * (128.0 * shift) * t)
            * math.exp(-t * 22.0)
            * 0.55
        )
        rumble = (
            math.sin(2.0 * math.pi * (62.0 * shift) * t + math.sin(2.0 * math.pi * 14.0 * t) * 1.6)
            * 0.45
        )
        return math.tanh(
            (deep_sub + second_bass + sweep + earth_thud + rumble) * 2.15
        )

    snd = _build_custom_sound(0.36, _gen, volume=0.98, decay_rate=3.2)
    if snd is not None:
        snd.set_volume(1.0)
    _play_sound_obj(snd)


def play_giant_step_sound() -> None:
    """Pisada grave y pesada del Gigante al caminar."""
    if _SOUND_MUTED:
        return
    shift = _SFX_RNG.uniform(0.90, 1.06)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 78.0 * shift
        f1 = 32.0 * shift
        phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.28) * (t * t))
        sub = math.sin(2.0 * math.pi * (42.0 * shift) * t) * 0.88
        thump = (
            math.sin(2.0 * math.pi * (110.0 * shift) * t)
            * math.exp(-t * 30.0)
            * 0.40
        )
        return math.tanh((math.sin(phase) * 0.85 + sub + thump) * 1.85)

    snd = _build_custom_sound(0.16, _gen, volume=0.85, decay_rate=4.4)
    if snd is not None:
        snd.set_volume(1.0)
    _play_sound_obj(snd)


def play_giant_roar_sound() -> None:
    """Rugido grave de baja frecuencia para el Gigante."""
    if _SOUND_MUTED:
        return
    shift = _SFX_RNG.uniform(0.90, 1.05)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        base_f = (68.0 - 22.0 * pos) * shift
        growl_mod = math.sin(2.0 * math.pi * 19.0 * t) * 2.4
        phase = 2.0 * math.pi * base_f * t + growl_mod
        sub = math.sin(2.0 * math.pi * (38.0 * shift) * t) * 0.85
        chest = math.sin(phase * 0.5) * 0.70
        return math.tanh((math.sin(phase) * 0.90 + sub + chest) * 2.0)

    snd = _build_custom_sound(0.42, _gen, volume=0.95, decay_rate=3.0)
    if snd is not None:
        snd.set_volume(1.0)
    _play_sound_obj(snd)


def play_magikill_explosion_sound() -> None:
    """Detonación mágica grave con destello agudo para el Magikill."""
    if _SOUND_MUTED:
        return
    shift = _SFX_RNG.uniform(0.92, 1.08)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 135.0 * shift
        f1 = 34.0 * shift
        sweep_phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.42) * (t * t))
        boom = math.sin(sweep_phase) * 0.90
        sub = math.sin(2.0 * math.pi * (44.0 * shift) * t) * 0.78
        arc = (
            math.sin(2.0 * math.pi * (740.0 * shift) * t)
            * math.exp(-t * 24.0)
            * 0.34
        )
        return math.tanh((boom + sub + arc) * 1.75)

    snd = _build_custom_sound(0.28, _gen, volume=0.92, decay_rate=4.2)
    if snd is not None:
        snd.set_volume(1.0)
    _play_sound_obj(snd)


def play_leap_attack_sound() -> None:
    """Ataque en salto de Sword."""
    if _SOUND_MUTED:
        return
    shift = _SFX_RNG.uniform(0.94, 1.08)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 320.0 * shift
        f1 = 110.0 * shift
        phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.22) * (t * t))
        slam = math.sin(2.0 * math.pi * (155.0 * shift) * t) * 0.45
        return math.tanh((math.sin(phase) * 0.72 + slam) * 1.35)

    snd = _build_custom_sound(0.12, _gen, volume=0.45, decay_rate=6.0)
    _play_sound_obj(snd)


def play_spear_thrust_sound() -> None:
    """Estocada / golpe de lanza (unidad lanzatonio)."""
    if _SOUND_MUTED:
        return
    shift = _SFX_RNG.uniform(0.92, 1.08)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 195.0 * shift
        f1 = 68.0 * shift
        phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.22) * (t * t))
        low_thud = math.sin(2.0 * math.pi * (78.0 * shift) * t) * 0.65
        shaft = (
            math.sin(2.0 * math.pi * (380.0 * shift) * t)
            * math.exp(-t * 32.0)
            * 0.30
        )
        return math.tanh((math.sin(phase) * 0.85 + low_thud + shaft) * 1.65)

    snd = _build_custom_sound(0.14, _gen, volume=0.78, decay_rate=4.6)
    if snd is not None:
        snd.set_volume(1.0)
    _play_sound_obj(snd)


def play_shuriken_throw_sound() -> None:
    """Lanzamiento de shuriken (unidad ninja)."""

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 620.0
        f1 = 300.0
        phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.14) * (t * t))
        return math.sin(phase) * 0.58 + math.sin(phase * 1.5) * 0.16

    _play_cached("shuriken_throw_mid", 0.07, _gen, volume=0.30, decay_rate=7.5)


def play_shuriken_impact_sound() -> None:
    """Golpe seco y rápido al impactar un shuriken."""
    if _SOUND_MUTED:
        return
    shift = _SFX_RNG.uniform(0.94, 1.10)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 460.0 * shift
        f1 = 175.0 * shift
        phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.14) * (t * t))
        edge = (
            math.sin(2.0 * math.pi * (840.0 * shift) * t)
            * math.exp(-t * 45.0)
            * 0.32
        )
        return math.tanh((math.sin(phase) * 0.72 + edge) * 1.25)

    snd = _build_custom_sound(0.08, _gen, volume=0.40, decay_rate=6.8)
    _play_sound_obj(snd)


def play_ninja_slash_sound() -> None:
    """Corte cuerpo a cuerpo rápido de Ninja."""
    if _SOUND_MUTED:
        return
    shift = _SFX_RNG.uniform(0.96, 1.14)

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 580.0 * shift
        f1 = 235.0 * shift
        phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.14) * (t * t))
        whip = (
            math.sin(2.0 * math.pi * (980.0 * shift) * t)
            * math.exp(-t * 50.0)
            * 0.28
        )
        return math.tanh((math.sin(phase) * 0.68 + whip) * 1.2)

    snd = _build_custom_sound(0.08, _gen, volume=0.35, decay_rate=7.2)
    _play_sound_obj(snd)


def play_ninja_dodge_sound() -> None:
    """Esquive ágil de Ninja."""

    def _gen(t: float, pos: float) -> float:
        _ = pos
        phase = 2.0 * math.pi * (240.0 * t + 95.0 * t * t)
        return math.sin(phase) * 0.48

    _play_cached("ninja_dodge_mid", 0.07, _gen, volume=0.28, decay_rate=6.8)


def play_crit_hit_sound() -> None:
    """Golpe crítico de Lanzatonio o Ninja."""

    def _gen(t: float, pos: float) -> float:
        _ = pos
        f0 = 690.0
        f1 = 260.0
        phase = 2.0 * math.pi * (f0 * t + ((f1 - f0) / 0.16) * (t * t))
        spark = (
            math.sin(2.0 * math.pi * 1120.0 * t) * math.exp(-t * 45.0) * 0.35
        )
        return math.tanh((math.sin(phase) * 0.70 + spark) * 1.3)

    _play_cached("crit_hit_mid", 0.10, _gen, volume=0.44, decay_rate=6.5)


def play_melee_hit_sound() -> None:
    """Impacto cuerpo a cuerpo genérico."""

    def _gen(t: float, pos: float) -> float:
        _ = pos
        phase = 2.0 * math.pi * (210.0 * t - 65.0 * t * t)
        return math.tanh(math.sin(phase) * 1.35)

    _play_cached("melee_hit_mid", 0.08, _gen, volume=0.34, decay_rate=6.5)


def play_unit_death_sound() -> None:
    """Caída / eliminación de unidad."""

    def _gen(t: float, pos: float) -> float:
        _ = pos
        phase = 2.0 * math.pi * (135.0 * t - 55.0 * t * t)
        return math.tanh(math.sin(phase) * 1.45)

    _play_cached("unit_death_mid", 0.16, _gen, volume=0.42, decay_rate=5.2)