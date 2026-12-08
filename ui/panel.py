import pygame

def build_panel(image, size, corner):
    """Stretch a frame to any size without deforming its corners"""
    # Each pixel can have their own transparancy level
    panel = pygame.Surface(size, pygame.SRCALPHA)
    
    columns = _slices(image.get_width(), size[0], corner)
    rows = _slices(image.get_height(), size[1], corner)
    for source_x, source_width, target_x, target_width in columns:
        for source_y, source_height, target_y, target_height in rows:
            piece = image.subsurface((source_x, source_y, source_width, source_height))
            panel.blit(pygame.transform.scale(piece, (target_width, target_height)), (target_x, target_y))
    return panel


def _slices(source, target, corner) -> list[tuple[int, int, int, int]]:
    """Source start and length, target start and length of the three slices of one axis"""
    return [
        (0, corner, 0, corner),
        (corner, source - 2 * corner, corner, target - 2 * corner),
        (source - corner, corner, target - corner, corner),
    ]
