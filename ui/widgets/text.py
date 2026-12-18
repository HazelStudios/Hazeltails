import pygame

from ui.settings import UI_OUTLINE_COLOR, UI_SHADOW_OFFSET


def shadowed_text(font: pygame.font.Font, text: str, color: tuple[int, int, int]) -> pygame.Surface:
    glyphs = font.render(text, False, color)
    shadow = font.render(text, False, UI_OUTLINE_COLOR)
    image = pygame.Surface((glyphs.get_width() + UI_SHADOW_OFFSET, glyphs.get_height() + UI_SHADOW_OFFSET), pygame.SRCALPHA)
    image.blit(shadow, (UI_SHADOW_OFFSET, UI_SHADOW_OFFSET))
    image.blit(glyphs, (0, 0))
    return image
