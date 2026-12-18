import pygame

from entities.melee.settings import MELEE_ATTACK_COLOR
from entities.npc.flyweight import NPCFlyweight
from entities.npc.npc import NPC
from entities.npc.settings import (
    NPC_ATTACK_DECISION_COLOR,
    NPC_HEALTH_BAR_GAP,
    NPC_HEALTH_BAR_SIZE,
    NPC_VISION_COLOR,
)
from entities.player.hazel import Hazel
from entities.player.settings import PLAYER_ANIMATIONS, PLAYER_COLORS, PLAYER_SIZE, PLAYER_SPRITE_ANCHOR, PLAYER_SPRITE_DIR
from entities.projectile.flyweight import ProjectileFlyweight
from entities.projectile.settings import PROJECTILE_ANIMATIONS, PROJECTILE_SPRITE_DIR
from entities.settings import HIT_FLASH_COLOR
from scenes.level.level_view import ActorView, ProjectileView, player_sprite
from settings import HEALTH_BAR_BACKGROUND_COLOR, HEALTH_BAR_BORDER_COLOR, HEALTH_BAR_COLOR
from system.graphics.camera import Camera
from system.graphics.sprite_sheet import SpriteSet
from system.physics.geometry import Rect
from world.level import Level
from world.level_list import LevelEntry
from world.objects import Barrier
from world.settings import BARRIER_SPRITE_PATH, ENDING_SPRITE_PATH, TILE_SIZE
from world.terrain import build_terrain


def draw_health_bar(surface: pygame.Surface, rect: pygame.Rect, health) -> None:
    pygame.draw.rect(surface, HEALTH_BAR_BACKGROUND_COLOR, rect)
    fill = rect.copy()
    fill.width = round(rect.width * health.ratio)
    pygame.draw.rect(surface, HEALTH_BAR_COLOR, fill)
    pygame.draw.rect(surface, HEALTH_BAR_BORDER_COLOR, rect, 1)


class LevelRenderer:
    """Draws everything that lives in the world, as seen by the camera"""

    def __init__(
        self, camera: Camera, npc_flyweights: dict[str, NPCFlyweight], projectiles: list[ProjectileFlyweight]
    ):
        self.camera = camera
        self.npc_flyweights = npc_flyweights
        self.projectiles = projectiles  # indexed by ProjectileView.kind
        self.player_sprites = {player_sprite(index): color for index, color in enumerate(PLAYER_COLORS)}
        red, green, blue, alpha = HIT_FLASH_COLOR
        self.flash_color = tuple(channel * alpha // 255 for channel in (red, green, blue))
        self.sprite_sets: dict[tuple, SpriteSet] = {}  # by directory and color
        self.world: pygame.Surface | None = None
        self.barrier_tile = pygame.image.load(BARRIER_SPRITE_PATH).convert_alpha()

    def load_world(self, level: Level, entry: LevelEntry):
        """Load background, terrain and ending"""
        self.world = pygame.Surface(level.bounds.size).convert()
        background = pygame.image.load(entry.background)
        if background.get_size() != level.bounds.size:
            raise ValueError(f"{entry.background} is {background.get_size()}, expected {level.bounds.size}")
        self.world.blit(background, (0, 0))
        self.world.blit(build_terrain(level.bounds, level.objects), (0, 0))
        self.world.blit(pygame.image.load(ENDING_SPRITE_PATH), level.ending.rect)

    def load_sprites(self, npc_kinds: set[str]):
        """Load sprites with the level"""
        for color in self.player_sprites.values():
            self._player_sprites(color)
        for kind in npc_kinds:
            if self.npc_flyweights[kind].sprites is not None:
                self._npc_sprites(self.npc_flyweights[kind])
        for flyweight in self.projectiles:
            if flyweight.sprite is not None:
                self._projectile_sprites(flyweight)

    def draw_world(self, surface: pygame.Surface) -> None:
        """Only the part of the world on screen is copied"""
        surface.blit(self.world, (0, 0), self.camera.view)

    def draw_barriers(self, surface: pygame.Surface, barriers: list[Barrier]) -> None:
        for barrier in barriers:
            if not self.camera.sees(barrier.rect):
                continue
            area = self.camera.apply(barrier.rect)
            for x in range(area.left, area.right, TILE_SIZE):
                for y in range(area.top, area.bottom, TILE_SIZE):
                    surface.blit(self.barrier_tile, (x, y))

    def draw_actor(self, surface: pygame.Surface, view: ActorView) -> None:
        """Views from the network are checked here, what this version can't draw is skipped"""
        if view.sprite in self.player_sprites:
            size, sprites, color = PLAYER_SIZE, self._player_sprites(self.player_sprites[view.sprite]), None
        elif view.sprite in self.npc_flyweights:
            flyweight = self.npc_flyweights[view.sprite]
            sprites = None if flyweight.sprites is None else self._npc_sprites(flyweight)
            size, color = flyweight.size, flyweight.color
        else:
            return
        rect = Rect(0, 0, *size)
        rect.set_midbottom(*view.feet)
        if not self.camera.sees(rect):
            return
        if sprites is None:
            pygame.draw.rect(surface, color, self.camera.apply(rect))
            if view.flash:
                self._draw_hit(surface, rect)
            return
        frames = sprites.frames.get(view.animation)
        if frames is None or not 0 <= view.frame < len(frames):
            return
        flash_color = self.flash_color if view.flash else None
        feet = self.camera.apply(rect).midbottom
        sprites.draw(surface, view.animation, view.frame, feet, view.facing, flash_color)

    def draw_npc_debug(self, surface: pygame.Surface, npc: NPC) -> None:
        if not npc.is_alive:
            return
        vision = npc.perception.vision_rect()
        if not self.camera.sees(npc.rect) and not self.camera.sees(vision):
            return
        self._draw_npc_health(surface, npc)
        pygame.draw.rect(surface, NPC_VISION_COLOR, self.camera.apply(npc.rect), 1)
        self._draw_melee(surface, npc)
        pygame.draw.rect(surface, NPC_VISION_COLOR, self.camera.apply(vision), 1)
        if npc.melee is not None:
            decision = self.camera.apply(npc.decision_rect(npc.facing))
            pygame.draw.rect(surface, NPC_ATTACK_DECISION_COLOR, decision, 1)

    def draw_projectile(self, surface: pygame.Surface, view: ProjectileView) -> None:
        if not 0 <= view.kind < len(self.projectiles):
            return
        flyweight = self.projectiles[view.kind]
        rect = Rect(0, 0, 2 * flyweight.radius, 2 * flyweight.radius)
        rect.set_center(*view.center)
        if not self.camera.sees(rect):
            return
        center = self.camera.apply(rect).center
        if flyweight.sprite is None:
            pygame.draw.circle(surface, flyweight.color, center, flyweight.radius)
            return
        index = PROJECTILE_ANIMATIONS[flyweight.sprite].frame_at(view.age)
        self._projectile_sprites(flyweight).draw(surface, flyweight.sprite, index, center, view.direction)

    def draw_player_debug(self, surface: pygame.Surface, player: Hazel) -> None:
        pygame.draw.rect(surface, NPC_VISION_COLOR, self.camera.apply(player.rect), 1)
        self._draw_melee(surface, player)

    def _player_sprites(self, color: tuple[int, int, int]) -> SpriteSet:
        return self._sprites(PLAYER_SPRITE_DIR, PLAYER_ANIMATIONS, PLAYER_SPRITE_ANCHOR, color)

    def _npc_sprites(self, flyweight: NPCFlyweight) -> SpriteSet:
        stats = flyweight.sprites
        return self._sprites(stats.directory, stats.clips, stats.anchor, flyweight.color)

    def _projectile_sprites(self, flyweight: ProjectileFlyweight) -> SpriteSet:
        return self._sprites(PROJECTILE_SPRITE_DIR, PROJECTILE_ANIMATIONS, None, flyweight.color)

    def _sprites(self, directory, clips, anchor, color) -> SpriteSet:
        """Sprites in that color, loaded only once"""
        if (directory, color) not in self.sprite_sets:
            self.sprite_sets[directory, color] = SpriteSet(directory, clips, anchor, color)
        return self.sprite_sets[directory, color]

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

    def _draw_hit(self, surface: pygame.Surface, world_rect: Rect) -> None:
        rect = self.camera.apply(world_rect)
        flash = pygame.Surface(rect.size, pygame.SRCALPHA)
        flash.fill(HIT_FLASH_COLOR)
        surface.blit(flash, rect)
