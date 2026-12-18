from system.physics.geometry import Rect
from system.settings import CAMERA_CULL_MARGIN

class Camera:
    """Translate world rectangles into screen coordinates without moving them"""

    def __init__(self, window_size, bounds: Rect):
        width, height = window_size
        self.view = Rect(0, 0, width, height)  # part of the world on screen
        self.bounds = bounds

    def follow(self, target: Rect):
        self.view.set_center(target.centerx, target.centery)
        # Never show what is past the limits of the level
        if self.view.right > self.bounds.right:
            self.view.set_right(self.bounds.right)
        if self.view.left < self.bounds.left:
            self.view.set_left(self.bounds.left)
        if self.view.bottom > self.bounds.bottom:
            self.view.set_bottom(self.bounds.bottom)
        if self.view.top < self.bounds.top:
            self.view.set_top(self.bounds.top)

    def apply(self, rect):
        return rect.move(-self.view.x, -self.view.y)

    def sees(self, rect):
        return self.view.grow(CAMERA_CULL_MARGIN).colliderect(rect)
