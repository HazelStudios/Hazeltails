import pygame

from entities.melee.settings import MELEE_ATTACK_COLOR
from entities.npc.npc import NPC
from entities.npc.settings import (
    NPC_ATTACK_DECISION_COLOR,
    NPC_HEALTH_BAR_GAP,
    NPC_HEALTH_BAR_SIZE,
    NPC_VISION_COLOR,
)
from entities.player.hazel import Hazel
from entities.player.settings import (
    PLAYER_ANIMATIONS,
    PLAYER_FRAME_SIZE,
    PLAYER_SPRITE_ANCHOR,
    PLAYER_SPRITE_DIR,
)
from entities.projectile.flyweight import ProjectileFlyweight
from entities.projectile.settings import PROJECTILE_SPRITE_DIR, PROJECTILE_SPRITES
from entities.settings import HIT_FLASH_COLOR
from settings import HEALTH_BAR_BACKGROUND_COLOR, HEALTH_BAR_BORDER_COLOR, HEALTH_BAR_COLOR, PIXEL_SCALE
from system.camera import Camera
from system.sprite_sheet import SpriteSet
from world.objects import WorldObject
from world.settings import BACKGROUND_COLOR, SURFACE_COLORS


def draw_health_bar(surface: pygame.Surface, rect: pygame.Rect, health) -> None:
    pygame.draw.rect(surface, HEALTH_BAR_BACKGROUND_COLOR, rect)
    fill = rect.copy()
    fill.width = round(rect.width * health.ratio)
    pygame.draw.rect(surface, HEALTH_BAR_COLOR, fill)
    pygame.draw.rect(surface, HEALTH_BAR_BORDER_COLOR, rect, 1)


class LevelRenderer:
    """Draws everything that lives in the world, as seen by the camera"""

    def __init__(self, camera: Camera):
        self.camera = camera
        red, green, blue, alpha = HIT_FLASH_COLOR
        self.flash_color = tuple(channel * alpha // 255 for channel in (red, green, blue))
        self.player_sprites: dict[tuple[int, int, int], SpriteSet] = {}  # one set per player color
        self.projectile_sprites: dict[ProjectileFlyweight, SpriteSet] = {}

    def draw_world(self, surface: pygame.Surface, objects: list[WorldObject]) -> None:
        surface.fill(BACKGROUND_COLOR)
        for item in objects:
            if self.camera.sees(item.rect):
                pygame.draw.rect(surface, SURFACE_COLORS[item.surface], self.camera.apply(item.rect))

    def draw_npc(self, surface: pygame.Surface, npc: NPC, show_vision: bool) -> None:
        if not npc.is_alive:
            return
        vision = npc.perception.vision_rect()
        if not self.camera.sees(npc.rect) and not (show_vision and self.camera.sees(vision)):
            return
        pygame.draw.rect(surface, npc.flyweight.color, self.camera.apply(npc.rect))
        self._draw_hit(surface, npc)
        self._draw_npc_health(surface, npc)
        self._draw_melee(surface, npc)
        if show_vision:
            pygame.draw.rect(surface, NPC_VISION_COLOR, self.camera.apply(vision), 1)
            if npc.melee is not None:
                decision = self.camera.apply(npc.decision_rect(npc.facing))
                pygame.draw.rect(surface, NPC_ATTACK_DECISION_COLOR, decision, 1)

    def draw_projectile(self, surface: pygame.Surface, projectile) -> None:
        if not self.camera.sees(projectile.rect):
            return
        flyweight = projectile.flyweight
        center_x, center_y = self.camera.apply(projectile.rect).center
        if flyweight.sprite is None:
            pygame.draw.circle(surface, flyweight.color, (center_x, center_y), flyweight.radius)
            return
        spec = PROJECTILE_SPRITES[flyweight.sprite]
        index = int(projectile.age / spec["frame_time"]) % spec["frames"]
        sprites = self._projectile_sprites(flyweight)
        frame = sprites.frame(flyweight.sprite, index, projectile.direction)
        anchor_x, anchor_y = sprites.anchor(flyweight.sprite, projectile.direction)
        surface.blit(frame, (center_x - anchor_x, center_y - anchor_y))

    def _projectile_sprites(self, flyweight: ProjectileFlyweight) -> SpriteSet:
        if flyweight not in self.projectile_sprites:
            spec = PROJECTILE_SPRITES[flyweight.sprite]
            width, height = spec["frame_size"]
            self.projectile_sprites[flyweight] = SpriteSet(
                PROJECTILE_SPRITE_DIR,
                {flyweight.sprite: spec},
                (width, height),
                (width // 2, height // 2),
                PIXEL_SCALE,
                self.flash_color,
                flyweight.color,
            )
        return self.projectile_sprites[flyweight]

    def draw_player(self, surface: pygame.Surface, player: Hazel, show_debug: bool) -> None:
        animator = player.animator
        # The swing keeps the side it started on, even if Hazel turns during it
        attacking = player.fsm.current is player.attack_state
        facing = player.melee.facing if attacking else player.facing
        flash = player.is_alive and player.flash_visible
        sprites = self._player_sprites(player.color)
        frame = sprites.frame(animator.name, animator.frame_index, facing, flash)
        anchor_x, anchor_y = sprites.anchor(animator.name, facing)
        feet_x, feet_y = self.camera.apply(player.rect).midbottom
        surface.blit(frame, (feet_x - anchor_x, feet_y - anchor_y))
        if show_debug:
            pygame.draw.rect(surface, NPC_VISION_COLOR, self.camera.apply(player.rect), 1)
            self._draw_melee(surface, player)

    def _player_sprites(self, color) -> SpriteSet:
        if color not in self.player_sprites:
            self.player_sprites[color] = SpriteSet(
                PLAYER_SPRITE_DIR,
                PLAYER_ANIMATIONS,
                PLAYER_FRAME_SIZE,
                PLAYER_SPRITE_ANCHOR,
                PIXEL_SCALE,
                self.flash_color,
                color,
            )
        return self.player_sprites[color]

    def _draw_melee(self, surface: pygame.Surface, entity) -> None:
        """Debug outline of the hitbox while the attack is running"""
        if entity.melee is None or entity.fsm.current is not entity.attack_state:
            return
        if not entity.melee.is_active(entity.attack_timer):
            return
        pygame.draw.rect(surface, MELEE_ATTACK_COLOR, self.camera.apply(entity.melee.hitbox(entity)), 1)

    def _draw_npc_health(self, surface: pygame.Surface, npc: NPC) -> None:
        npc_rect = self.camera.apply(npc.rect)
        bar = pygame.Rect((0, 0), NPC_HEALTH_BAR_SIZE)
        bar.midbottom = (npc_rect.centerx, npc_rect.top - NPC_HEALTH_BAR_GAP)
        draw_health_bar(surface, bar, npc.health)

    def _draw_hit(self, surface: pygame.Surface, entity) -> None:
        if not entity.flash_visible:
            return
        rect = self.camera.apply(entity.rect)
        flash = pygame.Surface(rect.size, pygame.SRCALPHA)
        flash.fill(HIT_FLASH_COLOR)
        surface.blit(flash, rect)
