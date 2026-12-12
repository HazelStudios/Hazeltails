from typing import Protocol

import pygame

from system.settings import COLLISION_QUERY_MARGIN, GRAVITY, MAX_FALL_SPEED
from world.objects import WorldObject


class KinematicBody(Protocol):
    position: pygame.Vector2
    velocity: pygame.Vector2
    rect: pygame.Rect
    on_ground: bool


def swept_rect(body: KinematicBody, dt: float) -> pygame.Rect:
    """Area the body can touch during its next move_and_collide"""
    velocity_y = min(body.velocity.y + GRAVITY * dt, MAX_FALL_SPEED)
    moved = body.rect.copy()
    moved.x = round(body.position.x + body.velocity.x * dt)
    moved.y = round(body.position.y + velocity_y * dt)
    return body.rect.union(moved).inflate(2 * COLLISION_QUERY_MARGIN, 2 * COLLISION_QUERY_MARGIN)


def move_and_collide(body: KinematicBody, dt: float, objects: list[WorldObject]) -> None:
    """Apply gravity, move the body and resolve collisions per axis"""
    body.velocity.y = min(body.velocity.y + GRAVITY * dt, MAX_FALL_SPEED)

    # Resolve each axis separately so touching a wall does not stop a fall
    body.position.x += body.velocity.x * dt
    body.rect.x = round(body.position.x)
    for item in objects:
        if item.solid and body.rect.colliderect(item.rect):
            if body.velocity.x > 0:
                body.rect.right = item.rect.left
            elif body.velocity.x < 0:
                body.rect.left = item.rect.right
            else:
                continue
            body.position.x = body.rect.x
            body.velocity.x = 0

    previous_bottom = body.rect.bottom
    body.position.y += body.velocity.y * dt
    body.rect.y = round(body.position.y)
    body.on_ground = False
    for item in objects:
        # A platform only holds a body that was fully above it
        if not item.solid and (body.velocity.y <= 0 or previous_bottom > item.rect.top):
            continue
        if body.rect.colliderect(item.rect):
            if body.velocity.y > 0:
                body.rect.bottom = item.rect.top
                body.on_ground = True
            elif body.velocity.y < 0:
                body.rect.top = item.rect.bottom
            else:
                continue
            body.position.y = body.rect.y
            body.velocity.y = 0

    # Rect uses integers: a tiny downward step may not overlap the floor yet
    if body.velocity.y >= 0:
        body.on_ground = any(
            body.rect.bottom == item.rect.top
            and body.rect.left < item.rect.right
            and body.rect.right > item.rect.left
            for item in objects
        )
