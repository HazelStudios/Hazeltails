from collections.abc import Callable
from pathlib import Path

from constants import END_GAME_OVER, END_WIN, PLAYER_ACTIVE, TEAM_PLAYER
from entities.npc.manager import NPCManager
from entities.player.hazel import Hazel
from entities.player.loadout import WeaponEntry
from entities.player.settings import (
    PLAYER_COLORS,
    PLAYER_FALL_DAMAGE,
    PLAYER_GAME_OVER_DELAY,
    PLAYER_SIZE,
    PLAYER_WIN_DELAY,
)
from entities.projectile.manager import ProjectileManager
from entities.projectile.settings import PROJECTILE_POOL_SIZE
from net.settings import GUEST_SLOT, HOST_SLOT, SNAPSHOT_INTERVAL
from scenes.base import Scene
from scenes.level.entity_factory import EntityFactory, projectile_flyweights, standing_at
from scenes.level.level_renderer import LevelRenderer
from scenes.level.level_ui import build_huds, draw_level_ui, handle_level_key, player_results
from scenes.level.level_view import ProjectileView, Snapshot, player_sprite, view_of
from scenes.level.local_session import LocalSession
from scenes.level.player_roster import PlayerRoster, Spectator
from settings import KEY_UP, NET_LOST, NET_MESSAGE, WINDOW_SIZE
from system.graphics.camera import Camera
from system.input.input_handler import InputHandler, InputState, commands_for
from system.patterns.event_queue import Event, EventQueue
from system.patterns.spatial_grid import SpatialGrid
from system.physics.geometry import Rect
from system.settings import COLLISION_CELL_SIZE, GAME_OVER_MUSIC, WIN_MUSIC
from ui.end_screen import EndScreen
from ui.pause_menu import PauseMenu
from ui.settings import (
    GAME_OVER_RETRY_LABEL,
    GAME_OVER_TITLE,
    GAME_OVER_TITLE_COLOR,
    GUEST_LEFT_LABEL,
    GUEST_LEFT_NOTICE_TIME,
    UI_SCALE,
    WIN_NEXT_LABEL,
    WIN_TITLE,
    WIN_TITLE_COLOR,
)
from ui.widgets.canvas import UICanvas
from ui.widgets.menu import MenuItem
from world.level import Level
from world.level_list import LevelEntry


class LevelScene(Scene):
    """Simulates the level: alone, or as the host of a multiplayer game, which then never pauses"""

    local_index = HOST_SLOT

    def __init__(
        self,
        entry: LevelEntry,
        weapons: list[WeaponEntry],  # one per player
        on_exit: Callable[[], None],
        on_next: Callable[[], None] | None,  # None: this is the last level
        on_retry: Callable[[], None] | None = None,  # None: restart here
        session=None,  # HostSession of a multiplayer game, None in single player
    ):
        super().__init__()
        self.level = Level(entry.path)
        self.weapons = weapons
        self.level_music = entry.music
        self.unsent_sounds: list[tuple[str, int, int]] = []  # for the guest, until the next snapshot
        self.on_exit = on_exit
        self.session = session or LocalSession()
        self.projectile_manager = ProjectileManager(PROJECTILE_POOL_SIZE, COLLISION_CELL_SIZE)
        self.entity_factory = EntityFactory(
            self.level.fixed_colliders, self.level.barriers, self.projectile_manager, self.play_sound
        )
        projectiles = projectile_flyweights(self.entity_factory.npc_flyweights)
        self.projectile_kinds = {flyweight: index for index, flyweight in enumerate(projectiles)}
        self.melee_targets = SpatialGrid(COLLISION_CELL_SIZE)  # only NPCs, no friendly fire
        self.npcs = NPCManager(COLLISION_CELL_SIZE)
        self.camera = Camera(WINDOW_SIZE, self.level.bounds)
        self.renderer = LevelRenderer(self.camera, self.entity_factory.npc_flyweights, projectiles)
        self.input_handler = InputHandler()
        self.ui_canvas = UICanvas(WINDOW_SIZE, UI_SCALE)
        self.huds = build_huds(weapons)
        self.pause_menu = PauseMenu()
        retry = MenuItem(GAME_OVER_RETRY_LABEL, on_retry or self.reset)
        next_level = MenuItem(WIN_NEXT_LABEL, on_next, enabled=on_next is not None)
        self.game_over = EndScreen(GAME_OVER_TITLE, GAME_OVER_TITLE_COLOR, retry, on_exit, self.sounds.append)
        self.win = EndScreen(WIN_TITLE, WIN_TITLE_COLOR, next_level, on_exit, self.sounds.append)
        self.show_debug = False
        self.paused = False
        self.notice_time = 0.0  # left of the guest left notice
        self.reset()
        self.renderer.load_world(self.level, entry)
        self.renderer.load_sprites({spawn.kind for spawn in self.level.npc_spawns})

    def reset(self):
        self.level.set_barriers(closed=True)
        self.projectile_manager.clear()
        self.projectile_manager.set_obstacles(self.level.ground)
        self.roster = PlayerRoster([
            self.entity_factory.build_player(self.level.spawn, entry, self.melee_targets, PLAYER_COLORS[index])
            for index, entry in enumerate(self.weapons)
        ])
        self.npcs.spawn(self.entity_factory.build_npc, self.level.npc_spawns)
        self.npcs.set_players(self.roster.active())
        self.input_handler.clear()
        self.death_timer = 0.0
        self.won = False
        self.win_timer = 0.0
        self.steps = 0
        self.end_screen: EndScreen | None = None  # the one that is open
        self.spectator = Spectator(self.local_index)
        self.camera.follow(self.roster.players[self.local_index].rect)

    @property
    def music(self) -> Path | None:
        if self.won:
            return WIN_MUSIC
        if not self.roster.active():
            return GAME_OVER_MUSIC if self.end_screen is not None else None
        return self.level_music

    def play_sound(self, name: str, where: Rect) -> None:
        """In multiplayer each player only hears what is on their screen"""
        if len(self.weapons) == 1 or self.camera.sees(where):
            self.sounds.append(name)
        self.unsent_sounds.append((name, int(where.centerx), int(where.centery)))

    def set_menu_open(self, is_open):
        self.pause_menu.is_open = is_open
        self.paused = is_open and self.session.pauses
        self.input_handler.clear()

    def show_end_screen(self, screen: EndScreen):
        self.set_menu_open(False)
        screen.open(player_results(self.roster.statuses()) if screen is self.win else ())
        self.end_screen = screen

    def poll(self, queue: EventQueue) -> None:
        self.session.poll(queue)

    def handle_event(self, event: Event):
        if event.type in (NET_MESSAGE, NET_LOST):
            self.session.handle_event(event)
        elif event.type == KEY_UP:
            self.input_handler.handle_event(event)
        elif self.end_screen is not None:
            self.end_screen.handle_event(event)
        elif handle_level_key(self, event, self.on_exit):
            pass
        elif event.is_press("toggle_debug"):
            self.show_debug = not self.show_debug
        else:
            self.input_handler.handle_event(event)

    def hittables(self) -> list:
        """Entities that attacks can currently hit"""
        return [*self.roster.active(), *self.npcs.alive()]

    def player_inputs(self) -> list[InputState]:
        """Fetch the input states for all players"""
        local = InputState() if self.pause_menu.is_open else self.input_handler.sample()
        return [local, *self.session.remote_inputs()][:len(self.roster.players)]

    def update(self, dt):
        """Update the level simulation, and send a snapshot to the guest if needed"""
        if not self.session.ready:
            return
        self.notice_time = max(0.0, self.notice_time - dt)
        if self.session.guest_left and GUEST_SLOT < len(self.roster.players) and GUEST_SLOT not in self.roster.gone:
            self.roster.leave(GUEST_SLOT)
            self.notice_time = GUEST_LEFT_NOTICE_TIME
        if self.paused or self.end_screen is not None:
            return
        if self.won:
            self.update_win(dt)
        else:
            self.update_play(dt)
        followed = self.spectator.update(dt, self.roster.states())
        self.camera.follow(self.roster.players[followed].rect)
        self.steps += 1
        if self.steps % SNAPSHOT_INTERVAL == 0 or self.end_screen is not None:
            self.session.send(self.snapshot)
            self.unsent_sounds.clear()

    def update_play(self, dt):
        # Melee swings happen inside player.update, so the grid must be ready before it
        self.melee_targets.clear()
        for npc in self.npcs.alive():
            self.melee_targets.insert(npc, npc.rect)
        for index, state in enumerate(self.player_inputs()):
            if self.roster.state_of(index) == PLAYER_ACTIVE:
                for command in commands_for(state):
                    command.execute(self.roster.players[index])
        for _, player in self.roster.present():
            player.update(dt, self.level.collider_grid)
        self.npcs.set_players(self.roster.active())
        self.npcs.update(dt, self.level.collider_grid, self.level.bounds)
        self.npcs.touch_players(self.level.ground)
        self.projectile_manager.update(dt, self.level.bounds, self.hittables())
        if self.level.barriers_closed and not self.npcs.has_guards():
            self.open_barriers()
        for index, player in enumerate(self.roster.players):
            if self.roster.state_of(index) != PLAYER_ACTIVE:
                continue
            if player.rect.top > self.level.bounds.bottom:
                self.respawn_player(player)
            elif self.at_ending(player):
                self.roster.finish(index)
        if self.roster.active():
            return
        if self.roster.finished:
            self.won = True
        else:
            self.death_timer += dt
            if self.death_timer >= PLAYER_GAME_OVER_DELAY:
                self.show_end_screen(self.game_over)

    def update_win(self, dt):
        """Only the players move, the rest of the level stays still"""
        for _, player in self.roster.present():
            player.update(dt, self.level.collider_grid)
        self.win_timer += dt
        if self.win_timer >= PLAYER_WIN_DELAY:
            self.show_end_screen(self.win)

    def open_barriers(self):
        self.level.set_barriers(closed=False)
        self.projectile_manager.set_obstacles(self.level.ground)
        self.npcs.use_nav_graph(self.entity_factory.open_nav_graph)

    def at_ending(self, player: Hazel) -> bool:
        return player.rect.collideany(self.level.ending_grid.query(player.rect))

    def respawn_player(self, player: Hazel):
        player.take_damage(PLAYER_FALL_DAMAGE)
        if player.is_alive:
            player.respawn_at(standing_at(self.level.spawn, PLAYER_SIZE))

    def npc_views(self):
        return [view_of(npc, npc.kind) for npc in self.npcs if npc.is_alive or npc.flyweight.sprites is not None]

    def projectile_views(self) -> list[ProjectileView]:
        # The players' projectiles go over the enemies'
        active = sorted(self.projectile_manager.active(), key=lambda p: p.owner.team == TEAM_PLAYER)
        return [
            ProjectileView(self.projectile_kinds[p.flyweight], p.rect.center, p.age, p.direction)
            for p in active if p.flyweight in self.projectile_kinds
        ]

    def player_views(self):
        views = [None] * len(self.roster.players)
        for index, player in self.roster.present():
            views[index] = view_of(player, player_sprite(index))
        return views

    def snapshot(self) -> Snapshot:
        end = {id(self.win): END_WIN, id(self.game_over): END_GAME_OVER}.get(id(self.end_screen))
        return Snapshot(self.npc_views(), self.projectile_views(), self.roster.statuses(), self.player_views(),
                        self.level.barriers_closed, end, list(self.unsent_sounds))

    def render(self, surface) -> None:
        self.renderer.draw_world(surface)
        if self.level.barriers_closed:
            self.renderer.draw_barriers(surface, self.level.barriers)
        for view in self.npc_views():
            self.renderer.draw_actor(surface, view)
        if self.show_debug:
            for npc in self.npcs:
                self.renderer.draw_npc_debug(surface, npc)
        for view in self.projectile_views():
            self.renderer.draw_projectile(surface, view)
        for index, player in self.roster.present():
            self.renderer.draw_actor(surface, view_of(player, player_sprite(index)))
            if self.show_debug:
                self.renderer.draw_player_debug(surface, player)
        draw_level_ui(self.ui_canvas, surface, self.huds, self.roster.statuses(), self.pause_menu, self.end_screen,
                      self.spectator.spectating, self.notice())

    def notice(self):
        if self.notice_time <= 0:
            return None
        return GUEST_LEFT_LABEL.format(number=GUEST_SLOT + 1), PLAYER_COLORS[GUEST_SLOT]

    def close(self) -> None:
        self.session.close()
