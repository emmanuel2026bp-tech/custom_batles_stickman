import os
import random
import pygame

from terrain_builders import (
    C_BORDER,
    build_procedural_8bit_amphitheater,
    build_procedural_8bit_green_field,
    build_procedural_8bit_menu_armory,
    build_procedural_8bit_ocean,
    pixelize_image_to_surface,
)

# aqui van los terrenos en partida, no modificar ni borrar contenido en este modulo

TERRAIN_MENU_ARMORY = "armeria_menu"
TERRAIN_MENU = "campo_verde"
TERRAIN_AMPHITHEATER = "coliseo"
TERRAIN_OCEAN = "ocean"

COMBAT_TERRAIN_VARIANTS = (TERRAIN_MENU, TERRAIN_AMPHITHEATER, TERRAIN_OCEAN)
TERRAIN_VARIANTS = (TERRAIN_MENU_ARMORY, *COMBAT_TERRAIN_VARIANTS)

_BOTTOM_FILL_COLORS: dict[str, tuple[int, int, int]] = {
    TERRAIN_MENU_ARMORY: (24, 26, 34),
    TERRAIN_MENU: (46, 98, 48),
    TERRAIN_AMPHITHEATER: (74, 92, 102),
    TERRAIN_OCEAN: (22, 68, 108),
}


class ArenaBackground:
    def __init__(
        self,
        width: int,
        height: int,
        world_w: int,
        image_path: str | None = None,
        terrain_variant: str | None = None,
    ):
        self.width = max(1, int(width))
        self.height = max(1, int(height))
        self.world_w = max(1, int(world_w))
        self.ground_y = self.height - 106
        self.image_path = image_path or self._resolve_default_image()
        self.terrain_variant = (
            terrain_variant
            if terrain_variant in TERRAIN_VARIANTS
            else TERRAIN_MENU_ARMORY
        )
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

    def set_menu_terrain(self) -> str:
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
        if self.terrain_variant == TERRAIN_MENU_ARMORY:
            armory_path = self._resolve_menu_armory_image()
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
            surf = build_procedural_8bit_green_field(
                self.world_w, self.height, self.ground_y, pixel_size=4
            )
        elif self.terrain_variant == TERRAIN_OCEAN:
            surf = build_procedural_8bit_ocean(
                self.world_w, self.height, self.ground_y, pixel_size=4
            )
        else:
            loaded_8bit = (
                pixelize_image_to_surface(
                    self.image_path, self.world_w, self.height, pixel_scale=4
                )
                if self.image_path
                else None
            )
            surf = (
                loaded_8bit
                if loaded_8bit is not None
                else build_procedural_8bit_amphitheater(
                    self.world_w, self.height, self.ground_y, pixel_size=4
                )
            )

        if self.terrain_variant not in (TERRAIN_MENU_ARMORY, TERRAIN_MENU):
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