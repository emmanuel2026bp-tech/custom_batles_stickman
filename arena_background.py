import os
import random
import pygame

from terrain_builders import (
    C_BORDER,
    build_procedural_8bit_amphitheater,
    build_procedural_8bit_green_field,
    build_procedural_8bit_menu_armory,
    build_procedural_8bit_menu_hall,
    build_procedural_8bit_night_forest,
    build_procedural_8bit_ocean,
    pixelize_image_to_surface,
)

# aqui van los terrenos en partida, no modificar ni borrar contenido en este modulo

DEFAULT_MENU_HALL_IMAGE_PATH = (
    r"C:\Users\Usuario\OneDrive\Escritorio\custom_batles_stickman\fondo_menu"
)

TERRAIN_MENU_HALL = "salon_menu"
TERRAIN_MENU_ARMORY = "armeria_menu"
TERRAIN_MENU = "campo_verde"
TERRAIN_AMPHITHEATER = "coliseo"
TERRAIN_OCEAN = "ocean"
TERRAIN_NIGHT_FOREST = "bosque_nocturno"

COMBAT_TERRAIN_VARIANTS = (
    TERRAIN_MENU,
    TERRAIN_AMPHITHEATER,
    TERRAIN_OCEAN,
    TERRAIN_NIGHT_FOREST,
)
TERRAIN_VARIANTS = (
    TERRAIN_MENU_HALL,
    TERRAIN_MENU_ARMORY,
    *COMBAT_TERRAIN_VARIANTS,
)

_BOTTOM_FILL_COLORS: dict[str, tuple[int, int, int]] = {
    TERRAIN_MENU_HALL: (18, 22, 42),
    TERRAIN_MENU_ARMORY: (24, 26, 34),
    TERRAIN_MENU: (46, 98, 48),
    TERRAIN_AMPHITHEATER: (74, 92, 102),
    TERRAIN_OCEAN: (22, 68, 108),
    TERRAIN_NIGHT_FOREST: (18, 10, 28),
}


class ArenaBackground:
    def __init__(
        self,
        width: int,
        height: int,
        world_w: int,
        image_path: str | None = None,
        terrain_variant: str | None = None,
        menu_hall_image_path: str | None = DEFAULT_MENU_HALL_IMAGE_PATH,
        custom_image_paths: dict[str, str] | None = None,
    ):
        self.width = max(1, int(width))
        self.height = max(1, int(height))
        self.world_w = max(1, int(world_w))
        self.ground_y = self.height - 106
        self.image_path = image_path or self._resolve_default_image()
        self.menu_hall_image_path = (
            menu_hall_image_path
            if menu_hall_image_path is not None
            else DEFAULT_MENU_HALL_IMAGE_PATH
        )
        self.custom_image_paths: dict[str, str] = dict(custom_image_paths or {})
        self.terrain_variant = (
            terrain_variant
            if terrain_variant in TERRAIN_VARIANTS
            else TERRAIN_MENU_HALL
        )
        self.terrain_surf = self._build_terrain_surface()

    @staticmethod
    def _resolve_image_from_path_or_dir(
        raw_path: str | None, preferred_names: tuple[str, ...] = ()
    ) -> str | None:
        if not raw_path:
            return None
        expanded = os.path.expanduser(
            os.path.expandvars(str(raw_path).strip().strip('"').strip("'"))
        )
        if not os.path.isabs(expanded):
            base_dir = os.path.dirname(os.path.abspath(__file__))
            rel_to_script = os.path.join(base_dir, expanded)
            if os.path.exists(rel_to_script):
                expanded = rel_to_script

        if os.path.isfile(expanded):
            return expanded

        if os.path.isdir(expanded):
            for name in preferred_names:
                candidate = os.path.join(expanded, name)
                if os.path.isfile(candidate):
                    return candidate
            valid_exts = (".png", ".jpg", ".jpeg", ".webp", ".bmp")
            for fname in sorted(os.listdir(expanded)):
                full = os.path.join(expanded, fname)
                if os.path.isfile(full) and fname.lower().endswith(valid_exts):
                    return full

        return None

    def set_menu_hall_image(
        self, image_path: str | None = DEFAULT_MENU_HALL_IMAGE_PATH
    ) -> str:
        """Establece la ruta de archivo o carpeta para el salón del menú y reconstruye si aplica."""
        self.menu_hall_image_path = image_path
        if self.terrain_variant == TERRAIN_MENU_HALL:
            self.terrain_surf = self._build_terrain_surface()
        return self.terrain_variant

    def set_terrain_image(self, variant: str, image_path: str | None) -> None:
        """Asigna una ruta de archivo o carpeta para cualquier variante de terreno."""
        if variant == TERRAIN_MENU_HALL:
            self.menu_hall_image_path = image_path
        elif image_path:
            self.custom_image_paths[variant] = image_path
        else:
            self.custom_image_paths.pop(variant, None)

        if self.terrain_variant == variant:
            self.terrain_surf = self._build_terrain_surface()

    @staticmethod
    def _resolve_default_image() -> str | None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = (
            os.path.join(base_dir, "image_2979dd.png"),
            os.path.join(base_dir, "amphitheater_8bit.png"),
            os.path.join(base_dir, "arena_8bit.png"),
            "image_2979dd.png",
        )
        for path in candidates:
            if os.path.isfile(path):
                return path
        return None

    @staticmethod
    def _resolve_menu_armory_image() -> str | None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = (
            os.path.join(base_dir, "image_344959.jpg"),
            os.path.join(base_dir, "menu_armory.jpg"),
            os.path.join(base_dir, "menu_armory.png"),
            "image_344959.jpg",
        )
        for path in candidates:
            if os.path.isfile(path):
                return path
        return None

    def _resolve_menu_hall_image(self) -> str | None:
        preferred = (
            "fondo_menu.img.jpeg",
            "fondo_menu.jpg",
            "fondo_menu.jpeg",
            "fondo_menu.png",
            "1000365056.jpg",
        )
        direct = self._resolve_image_from_path_or_dir(
            self.menu_hall_image_path, preferred
        )
        if direct:
            return direct

        fallback = self._resolve_image_from_path_or_dir(
            DEFAULT_MENU_HALL_IMAGE_PATH, preferred
        )
        if fallback:
            return fallback

        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = (
            os.path.join(base_dir, "fondo_menu.img.jpeg"),
            os.path.join(base_dir, "1000365056.jpg"),
            os.path.join(base_dir, "image_7257e6.jpg"),
            "fondo_menu.img.jpeg",
            "1000365056.jpg",
        )
        for path in candidates:
            if os.path.isfile(path):
                return path
        return None

    @staticmethod
    def _resolve_night_forest_image() -> str | None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidates = (
            os.path.join(base_dir, "image_717769.jpg"),
            os.path.join(base_dir, "night_forest.jpg"),
            os.path.join(base_dir, "night_forest.png"),
            os.path.join(base_dir, "bosque_nocturno.jpg"),
            "image_717769.jpg",
        )
        for path in candidates:
            if os.path.isfile(path):
                return path
        return None

    def sync_screen_size(self, screen: pygame.Surface) -> bool:
        """Adapta el terreno si cambia la altura de la ventana. Devuelve True si se reconstruyó."""
        sw, sh = screen.get_size()
        new_h = max(240, int(sh))
        new_w = max(320, int(sw))
        if new_h != self.height:
            self.width = new_w
            self.height = new_h
            self.ground_y = self.height - 106
            self.terrain_surf = self._build_terrain_surface()
            return True
        self.width = new_w
        return False

    def set_menu_terrain(self, image_path: str | None = None) -> str:
        if image_path is not None:
            self.menu_hall_image_path = image_path
        if (
            self.terrain_variant != TERRAIN_MENU_HALL
            or self.terrain_surf is None
            or image_path is not None
        ):
            self.terrain_variant = TERRAIN_MENU_HALL
            self.terrain_surf = self._build_terrain_surface()
        return self.terrain_variant

    def set_editor_terrain(self) -> str:
        if (
            self.terrain_variant != TERRAIN_MENU_ARMORY
            or self.terrain_surf is None
        ):
            self.terrain_variant = TERRAIN_MENU_ARMORY
            self.terrain_surf = self._build_terrain_surface()
        return self.terrain_variant

    def randomize_terrain(self, rng: random.Random | None = None) -> str:
        picker = rng if rng is not None else random
        self.terrain_variant = picker.choice(COMBAT_TERRAIN_VARIANTS)
        self.terrain_surf = self._build_terrain_surface()
        return self.terrain_variant

    def _build_terrain_surface(self) -> pygame.Surface:
        if self.terrain_variant == TERRAIN_MENU_HALL:
            hall_path = self._resolve_menu_hall_image()
            loaded_hall = (
                pixelize_image_to_surface(
                    hall_path,
                    self.world_w,
                    self.height,
                    pixel_scale=4,
                    fit_full=False,
                    colors=32,
                )
                if hall_path
                else None
            )
            surf = (
                loaded_hall
                if loaded_hall is not None
                else build_procedural_8bit_menu_hall(
                    self.world_w, self.height, self.ground_y, pixel_size=8
                )
            )
        elif self.terrain_variant == TERRAIN_MENU_ARMORY:
            custom_armory = self._resolve_image_from_path_or_dir(
                self.custom_image_paths.get(TERRAIN_MENU_ARMORY)
            )
            armory_path = custom_armory or self._resolve_menu_armory_image()
            loaded_armory = (
                pixelize_image_to_surface(
                    armory_path, self.world_w, self.height, pixel_scale=4
                )
                if armory_path
                else None
            )
            surf = (
                loaded_armory
                if loaded_armory is not None
                else build_procedural_8bit_menu_armory(
                    self.world_w, self.height, self.ground_y, pixel_size=4
                )
            )
        elif self.terrain_variant == TERRAIN_MENU:
            custom_field = self._resolve_image_from_path_or_dir(
                self.custom_image_paths.get(TERRAIN_MENU)
            )
            if custom_field:
                loaded_field = pixelize_image_to_surface(
                    custom_field, self.world_w, self.height, pixel_scale=4
                )
                surf = (
                    loaded_field
                    if loaded_field is not None
                    else build_procedural_8bit_green_field(
                        self.world_w, self.height, self.ground_y, pixel_size=4
                    )
                )
            else:
                surf = build_procedural_8bit_green_field(
                    self.world_w, self.height, self.ground_y, pixel_size=4
                )
        elif self.terrain_variant == TERRAIN_OCEAN:
            custom_ocean = self._resolve_image_from_path_or_dir(
                self.custom_image_paths.get(TERRAIN_OCEAN)
            )
            if custom_ocean:
                loaded_ocean = pixelize_image_to_surface(
                    custom_ocean, self.world_w, self.height, pixel_scale=4
                )
                surf = (
                    loaded_ocean
                    if loaded_ocean is not None
                    else build_procedural_8bit_ocean(
                        self.world_w, self.height, self.ground_y, pixel_size=4
                    )
                )
            else:
                surf = build_procedural_8bit_ocean(
                    self.world_w, self.height, self.ground_y, pixel_size=4
                )
        elif self.terrain_variant == TERRAIN_NIGHT_FOREST:
            custom_forest = self._resolve_image_from_path_or_dir(
                self.custom_image_paths.get(TERRAIN_NIGHT_FOREST)
            )
            forest_path = custom_forest or self._resolve_night_forest_image()
            loaded_forest = (
                pixelize_image_to_surface(
                    forest_path, self.world_w, self.height, pixel_scale=4
                )
                if forest_path
                else None
            )
            surf = (
                loaded_forest
                if loaded_forest is not None
                else build_procedural_8bit_night_forest(
                    self.world_w, self.height, self.ground_y, pixel_size=4
                )
            )
        else:
            custom_default = self._resolve_image_from_path_or_dir(
                self.custom_image_paths.get(TERRAIN_AMPHITHEATER)
            )
            active_default = custom_default or self._resolve_image_from_path_or_dir(
                self.image_path
            )
            loaded_8bit = (
                pixelize_image_to_surface(
                    active_default, self.world_w, self.height, pixel_scale=4
                )
                if active_default
                else None
            )
            surf = (
                loaded_8bit
                if loaded_8bit is not None
                else build_procedural_8bit_amphitheater(
                    self.world_w, self.height, self.ground_y, pixel_size=4
                )
            )

        if self.terrain_variant not in (
            TERRAIN_MENU_HALL,
            TERRAIN_MENU_ARMORY,
            TERRAIN_MENU,
        ):
            mid_x = self.world_w // 2
            for y in range(self.ground_y - 24, self.ground_y, 6):
                pygame.draw.rect(surf, C_BORDER, (mid_x - 2, y, 4, 4))

        return surf

    def draw(self, screen: pygame.Surface, cam_x: float) -> None:
        self.sync_screen_size(screen)
        sw, sh = screen.get_size()
        surf_h = self.terrain_surf.get_height()
        if surf_h < sh:
            fill_col = _BOTTOM_FILL_COLORS.get(self.terrain_variant, (24, 26, 34))
            screen.fill(fill_col, pygame.Rect(0, surf_h, sw, sh - surf_h))
        screen.blit(self.terrain_surf, (-int(round(cam_x)), 0))