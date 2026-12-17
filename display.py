
import os
import time

from PIL import Image


# The Waveshare 7.5" V2 panel.
SIZE = (800, 480)


class Display:
    def show(self, image: Image.Image) -> None:
        raise NotImplementedError

    def show_briefly(self, image: Image.Image, seconds: float) -> None:
        """Show image for this many seconds, then leave the screen blank."""
        self.show(image)
        time.sleep(seconds)
        self.show(Image.new("1", image.size, 1))

    def clear(self) -> None:
        raise NotImplementedError

    def flash(self, times: int = 1) -> None:
        """Flash the whole screen, ending blank. Mimics the e-paper's full refresh."""
        for _ in range(times):
            self.show(Image.new("1", SIZE, 0))
            time.sleep(0.3)
            self.show(Image.new("1", SIZE, 1))
            time.sleep(0.3)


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

    def clear(self) -> None:
        if self._screen is None:
            return
        self._screen.fill((255, 255, 255))
        self._pygame.display.flip()
        self._pygame.event.pump()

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

    def show_briefly(self, image: Image.Image, seconds: float) -> None:
        # Partial refresh: no flashing and much faster, but leaves faint ghosting
        # until the next full refresh. The panel stays awake throughout, because
        # the driver's sleep() takes over 2 seconds.
        epd = self._epd
        epd.init_part()
        epd.display_Partial(epd.getbuffer(image), 0, 0, epd.width, epd.height)
        time.sleep(seconds)
        blank = Image.new("1", image.size, 1)
        epd.display_Partial(epd.getbuffer(blank), 0, 0, epd.width, epd.height)
        epd.sleep()

    def clear(self) -> None:
        self._epd.init()
        self._epd.Clear()
        self._epd.sleep()

    def flash(self, times: int = 1) -> None:
        # Each full refresh flashes the panel black and white before settling.
        self._epd.init()
        for _ in range(times):
            self._epd.Clear()
        self._epd.sleep()


def from_env() -> Display:
    """Pick the display from CMT_DISPLAY: "window" (default) or "epaper"."""
    name = os.environ.get("CMT_DISPLAY", "window")
    if name == "window":
        return WindowDisplay()
    if name == "epaper":
        return EpaperDisplay()
    raise ValueError(f"Unknown CMT_DISPLAY: {name!r}")
