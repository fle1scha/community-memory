import os
import select
import sys

import capture
import db
import entries
import playback
import render
import search
import tags
import display as displays
from search import AUDIO

KEYWORDS = ("text",)

# Not available yet: these count as invalid input.
UNAVAILABLE = ("photo", "record")

# Set in the boot service. Running solo, an empty line is invalid input instead of quitting.
SOLO = os.environ.get("CMT_SOLO") == "1"

# How long "no tags found" stays on the screen.
NOT_FOUND_SECONDS = 2

# Clear the screen after this long without input, so an image doesn't stay on the e-paper.
IDLE_CLEAR_SECONDS = 300


def read_line(prompt: str, timeout: float | None) -> str | None:
    """Like input(), but returns None if nothing is typed within timeout seconds."""
    print(prompt, end="", flush=True)
    ready, _, _ = select.select([sys.stdin], [], [], timeout)
    if not ready:
        print()
        return None
    line = sys.stdin.readline()
    if not line:
        raise EOFError
    return line.rstrip("\n")


def ask_text() -> str:
    print("Type your text. Finish with a blank line.")
    lines = []
    while True:
        line = input()
        if not line.strip():
            if lines:
                break
            continue
        lines.append(line)
    return "\n".join(lines)


def ask_tags() -> list[str]:
    while True:
        raw = input("Tags, separated by commas: ")
        names = []
        for part in raw.split(","):
            if not part.strip():
                continue
            name = tags.normalize(part)
            if name not in names:
                names.append(name)
        if names:
            return names
        print("Add at least one tag so it can be found.")


def create(conn, keyword: str) -> None:
    if keyword == "text":
        body = ask_text()
        entries.add_text(conn, body, ask_tags())
        print("Saved.")
    elif keyword == "photo":
        path = capture.new_media_path(".jpg")
        try:
            capture.take_photo(path)
        except capture.CaptureError as error:
            print(error)
            return
        entries.add_image(conn, str(path), "photo", ask_tags())
        print("Saved.")
    elif keyword == "record":
        path = capture.new_media_path(".wav")
        try:
            duration = capture.record_audio(path)
        except capture.CaptureError as error:
            print(error)
            return
        entries.add_audio(conn, str(path), duration, ask_tags())
        print("Saved.")


def main() -> None:
    conn = db.connect()
    db.migrate(conn)
    display = displays.from_env()
    showing = False

    while True:
        try:
            line = read_line("> ", IDLE_CLEAR_SECONDS if showing else None)
        except (EOFError, KeyboardInterrupt):
            break
        if line is None:
            display.clear()
            showing = False
            continue
        word = line.strip()
        if not word and not SOLO:
            break
        if not word or word.lower() in UNAVAILABLE:
            display.flash(2)
            showing = False
            continue
        if word.lower() in KEYWORDS:
            display.flash(1)
            showing = False
            create(conn, word.lower())
            continue
        entry = search.find(conn, word)
        if entry is None:
            print("nothing found")
            display.show_briefly(render.render_message("no tags found"), NOT_FOUND_SECONDS)
            # Partial refreshes leave ghosting; let the idle timer do a full clear.
            showing = True
            continue
        if entry["medium"] == AUDIO:
            try:
                playback.play_audio(entry["content"][0])
            except playback.PlaybackError as error:
                print(error)
            continue
        try:
            image = render.render(entry)
        except NotImplementedError:
            print(f"Found an entry ({entry['medium']}), but it can't be shown yet.")
            continue
        display.show(image)
        showing = True


if __name__ == "__main__":
    main()