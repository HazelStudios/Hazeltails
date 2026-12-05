from typing import Protocol

import pygame

from system.settings import GRAVITY, MAX_FALL_SPEED


class KinematicBody(Protocol):
    position: pygame.Vector2
    velocity: pygame.Vector2
    rect: pygame.Rect
    on_ground: bool


def move_and_collide(body: KinematicBody, dt: float, platforms: list[pygame.Rect]) -> None:
    """Apply gravity, move the body and resolve collisions per axis"""
    body.velocity.y = min(body.velocity.y + GRAVITY * dt, MAX_FALL_SPEED)

    # Resolve each axis separately so touching a wall does not stop a fall
    body.position.x += body.velocity.x * dt
    body.rect.x = round(body.position.x)
    for platform in platforms:
        if body.rect.colliderect(platform):
            if body.velocity.x > 0:
                body.rect.right = platform.left
            elif body.velocity.x < 0:
                body.rect.left = platform.right
            else:
                continue
            body.position.x = body.rect.x
            body.velocity.x = 0

    body.position.y += body.velocity.y * dt
    body.rect.y = round(body.position.y)
    body.on_ground = False
    for platform in platforms:
        if body.rect.colliderect(platform):
            if body.velocity.y > 0:
                body.rect.bottom = platform.top
                body.on_ground = True
            elif body.velocity.y < 0:
                body.rect.top = platform.bottom
            else:
                continue
            body.position.y = body.rect.y
            body.velocity.y = 0

    # Rect uses integers: a tiny downward step may not overlap the floor yet
    if body.velocity.y >= 0:
        body.on_ground = any(
            body.rect.bottom == platform.top
            and body.rect.left < platform.right
            and body.rect.right > platform.left
            for platform in platforms
        )
