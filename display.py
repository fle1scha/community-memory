
import os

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


class EpaperDisplay(Display):
    """Waveshare 7.5" V2 e-paper on a Raspberry Pi."""

    def __init__(self) -> None:
        from waveshare_epd import epd7in5_V2

        self._epd = epd7in5_V2.EPD()

    def show(self, image: Image.Image) -> None:
        # Sleep after each refresh: leaving the panel powered can damage it.
        self._epd.init()
        self._epd.display(self._epd.getbuffer(image))
        self._epd.sleep()


def from_env() -> Display:
    """Pick the display from CMT_DISPLAY: "window" (default) or "epaper"."""
    name = os.environ.get("CMT_DISPLAY", "window")
    if name == "window":
        return WindowDisplay()
    if name == "epaper":
        return EpaperDisplay()
    raise ValueError(f"Unknown CMT_DISPLAY: {name!r}")
