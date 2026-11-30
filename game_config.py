# Configuración general de la ventana y el mundo de batalla
WIDTH = 1280
HEIGHT = 720
ARENA_WORLD_WIDTH = 2400

# Poblaciones aleatorias simultáneas por equipo en Batalla Random
RANDOM_BATTLE_POPULATIONS: tuple[int, ...] = (
    10,
    20,
    30,
    40,
    50,
    60,
    70,
    80,
    90,
    100,
)

# Colores distintivos por bando en la arena y en el HUD
TEAM_COLORS: dict[str, tuple[int, int, int]] = {
    "A": (255, 214, 54),  # Equipo A (Amarillo)
    "B": (245, 64, 64),    # Equipo B (Rojo)
}

# Estadísticas base y multiplicadores de daño por tipo de unidad
# Referencia de población: sword = 1, archidon = 2, lanzatonio = 3, ninja (Shadowrath) = 4, juggerknight = 5
UNIT_STATS: dict[str, dict[str, object]] = {
    "sword": {
        "label": "Sword",
        "weight": "ligero",
        "hp": 95,
        "atk": 8,
        "range": 38.0,
        "speed": 88.0,
        "cooldown": 1.0,
        "arrow_block_chance": 0.0,
        "leap_attack_chance": 0.20,
        "leap_damage_mult": 1.40,
        "color": (218, 134, 64),
        "vs_mult": {
            "sword": 1.0,
            "archidon": 1.0,
            "lanzatonio": 13.0 / 8.0,
            "ninja": 1.0,
            "juggerknight": 13.0 / 8.0,
        },
    },
    "archidon": {
        "label": "Archidon",
        "weight": "ligero",
        "hp": 75,
        "atk": 12,
        "range": 500.0,
        "speed": 82.0,
        "cooldown": 1.0,
        "arrow_block_chance": 0.0,
        "color": (92, 184, 118),
        "vs_mult": {
            "sword": 15.0 / 12.0,
            "archidon": 15.0 / 12.0,
            "lanzatonio": 1.0,
            "ninja": 15.0 / 12.0,
            "juggerknight": 1.0,
        },
    },
    "lanzatonio": {
        "label": "Lanzatonio",
        "weight": "pesado",
        "hp": 450,
        "atk": 12,
        "range": 50.0,
        "speed": 96.0,
        "cooldown": 1.3,
        "arrow_block_chance": 0.20,
        "color": (118, 152, 214),
        "vs_mult": {
            "sword": 18.0 / 15.0,
            "archidon": 18.0 / 15.0,
            "lanzatonio": 1.0,
            "ninja": 18.0 / 15.0,
            "juggerknight": 1.0,
        },
    },
    "ninja": {
        "label": "Shadowrath",
        "weight": "ligero",
        "hp": 220,
        "atk": 25,
        "range": 40.0,
        "ranged_range": 250.0,
        "shuriken_damage_mult": 0.50,
        "speed": 130.0,
        "cooldown": 0.70,
        "arrow_block_chance": 0.20,
        "crit_chance": 0.20,
        "crit_damage_mult": 1.25,
        "color": (42, 46, 58),
        "vs_mult": {
            "sword": 30.0 / 25.0,
            "archidon": 30.0 / 25.0,
            "lanzatonio": 1.0,
            "ninja": 30.0 / 25.0,
            "juggerknight": 1.0,
        },
    },
    "juggerknight": {
        "label": "Juggerknight",
        "weight": "pesado",
        "hp": 500,
        "atk": 17,
        "range": 30.0,
        "speed": 90.0,
        "cooldown": 1.3,
        "arrow_block_chance": 0.20,
        "global_block_chance": 0.20,
        "crit_chance": 0.25,
        "crit_damage_mult": 1.35,
        "knockback": 30.0,
        "charge_knockback": 60.0,
        "crit_knockback_mult": 1.30,
        "charge_trigger_dist": 250.0,
        "charge_chance": 0.50,
        "charge_speed_mult": 2.0,
        "charge_damage_mult": 1.50,
        "charge_stun_duration": 2.0,
        "stun_immunity_duration": 3.0,
        "color": (56, 62, 78),
        "vs_mult": {
            "sword": 1.0,
            "archidon": 1.0,
            "lanzatonio": 23.0 / 17.0,
            "ninja": 1.0,
            "juggerknight": 23.0 / 17.0,
        },
    },
}

# Presets globales de enfrentamientos: (clave, etiqueta, equipo_a, equipo_b, tope_poblacion)
GLOBAL_FIGHT_PRESETS: tuple[
    tuple[str, str, dict[str, int] | None, dict[str, int] | None, int], ...
] = (
    (
        "patrulla_inicial",
        "Patrulla Inicial",
        {"sword": 1, "archidon": 1, "lanzatonio": 1, "ninja": 1, "juggerknight": 1},
        {"sword": 1, "archidon": 1, "lanzatonio": 1, "ninja": 1, "juggerknight": 1},
        15,
    ),
    (
        "spearcher",
        "Spearcher",
        {"sword": 0, "archidon": 12, "lanzatonio": 5, "ninja": 0, "juggerknight": 0},
        {"sword": 0, "archidon": 5, "lanzatonio": 8, "ninja": 0, "juggerknight": 0},
        35,
    ),
    (
        "sword_vs_arco",
        "Sword vs Arco",
        {"sword": 20, "archidon": 0, "lanzatonio": 0, "ninja": 0, "juggerknight": 0},
        {"sword": 0, "archidon": 10, "lanzatonio": 0, "ninja": 0, "juggerknight": 0},
        20,
    ),
    (
        "arco_vs_lanza",
        "Arco vs Lanza",
        {"sword": 0, "archidon": 20, "lanzatonio": 0, "ninja": 0, "juggerknight": 0},
        {"sword": 0, "archidon": 0, "lanzatonio": 10, "ninja": 0, "juggerknight": 0},
        30,
    ),
    (
        "lanza_vs_sword",
        "Lanza vs Sword",
        {"sword": 0, "archidon": 0, "lanzatonio": 10, "ninja": 0, "juggerknight": 0},
        {"sword": 25, "archidon": 0, "lanzatonio": 0, "ninja": 0, "juggerknight": 0},
        30,
    ),
    (
        "ninja_vs_sword",
        "Shadowrath vs Sword",
        {"sword": 0, "archidon": 0, "lanzatonio": 0, "ninja": 10, "juggerknight": 0},
        {"sword": 40, "archidon": 0, "lanzatonio": 0, "ninja": 0, "juggerknight": 0},
        40,
    ),
    (
        "ninja_vs_arco",
        "Shadowrath vs Arco",
        {"sword": 0, "archidon": 0, "lanzatonio": 0, "ninja": 10, "juggerknight": 0},
        {"sword": 0, "archidon": 20, "lanzatonio": 0, "ninja": 0, "juggerknight": 0},
        40,
    ),
    (
        "ninja_vs_lanza",
        "Shadowrath vs Lanza",
        {"sword": 0, "archidon": 0, "lanzatonio": 0, "ninja": 10, "juggerknight": 0},
        {"sword": 1, "archidon": 0, "lanzatonio": 13, "ninja": 0, "juggerknight": 0},
        40,
    ),
    (
        "juggerknight_vs_sword",
        "Jugger vs Sword",
        {"sword": 0, "archidon": 0, "lanzatonio": 0, "ninja": 0, "juggerknight": 12},
        {"sword": 40, "archidon": 0, "lanzatonio": 0, "ninja": 0, "juggerknight": 0},
        60,
    ),
    (
        "juggerknight_vs_arco",
        "Jugger vs Arco",
        {"sword": 0, "archidon": 0, "lanzatonio": 0, "ninja": 0, "juggerknight": 12},
        {"sword": 0, "archidon": 30, "lanzatonio": 0, "ninja": 0, "juggerknight": 0},
        60,
    ),
    (
        "juggerknight_vs_lanza",
        "Jugger vs Lanza",
        {"sword": 0, "archidon": 0, "lanzatonio": 0, "ninja": 0, "juggerknight": 12},
        {"sword": 0, "archidon": 0, "lanzatonio": 20, "ninja": 0, "juggerknight": 0},
        60,
    ),
    (
        "juggerknight_vs_ninja",
        "Jugger vs Shadowrath",
        {"sword": 0, "archidon": 0, "lanzatonio": 0, "ninja": 0, "juggerknight": 12},
        {"sword": 0, "archidon": 0, "lanzatonio": 0, "ninja": 15, "juggerknight": 0},
        60,
    ),
    (
        "juggerknight_vanguardia",
        "Vanguardia Jugger",
        {"sword": 8, "archidon": 5, "lanzatonio": 0, "ninja": 3, "juggerknight": 3},
        {"sword": 8, "archidon": 5, "lanzatonio": 0, "ninja": 3, "juggerknight": 3},
        45,
    ),
    (
        "asedio_ninja",
        "Asedio Ninja",
        {"sword": 6, "archidon": 5, "lanzatonio": 8, "ninja": 0, "juggerknight": 0},
        {"sword": 0, "archidon": 0, "lanzatonio": 0, "ninja": 5, "juggerknight": 4},
        40,
    ),
    (
        "cataclismo_total",
        "Cataclismo Total",
        {"sword": 24, "archidon": 20, "lanzatonio": 12, "ninja": 12, "juggerknight": 12},
        {"sword": 24, "archidon": 20, "lanzatonio": 12, "ninja": 12, "juggerknight": 12},
        210,
    ),
)