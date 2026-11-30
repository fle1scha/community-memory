import capture
import db
import entries
import playback
import render
import search
import tags
from display import WindowDisplay
from search import AUDIO

KEYWORDS = ("text", "photo", "record")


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
    display = WindowDisplay()

    while True:
        try:
            word = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not word:
            break
        if word.lower() in KEYWORDS:
            create(conn, word.lower())
            continue
        entry = search.find(conn, word)
        if entry is None:
            print("nothing found")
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


if __name__ == "__main__":
    main()