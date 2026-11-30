
from PIL import Image


class Display:
    def show(self, image: Image.Image) -> None:
        raise NotImplementedError


class WindowDisplay(Display):
    """Stands in for the Waveshare on a desktop: shows the image in a window."""

    def __init__(self) -> None:
        import pygame

        self._pygame = pygame
        pygame.init()
        pygame.display.set_caption("Waveshare 7.5 V2")
        self._screen = None

    def show(self, image: Image.Image) -> None:
        pygame = self._pygame
        rgb = image.convert("RGB")
        if self._screen is None:
            self._screen = pygame.display.set_mode(rgb.size)
        surface = pygame.image.frombytes(rgb.tobytes(), rgb.size, "RGB")
        self._screen.blit(surface, (0, 0))
        pygame.display.flip()
        pygame.event.pump()

    def wait(self) -> None:
        """Keep the window open until it is closed."""
        pygame = self._pygame
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
            pygame.time.wait(50)
