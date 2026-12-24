# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow", "pyobjc-framework-Cocoa"]
# ///
"""Show a picture on the projector. The Mac sees the projector as the display "DLP PICO 4K" (HDMI).

    uv run tools/projector/pattern.py                  (test pattern)
    uv run tools/projector/pattern.py --white          (all mirrors on)
    uv run tools/projector/pattern.py --black          (all mirrors off)
    uv run tools/projector/pattern.py --image a.png    (your picture, 1 pixel = 1 mirror, centred)
    uv run tools/projector/pattern.py --save p.png     (write the test pattern to a file, show nothing)

Add --wait SECONDS to wait until the projector is on. Stop the program with Ctrl+C.
The program stops by itself when the projector is switched off or unplugged.
The picture is in a window without a frame that covers only the projector display.
"""

from __future__ import annotations

import argparse
import io
import signal
import sys
import time

NAME = "DLP"                     # part of the display name
BARS = (2, 4, 8, 16, 32)         # line widths of the test pattern, in mirrors


def test_pattern(width: int, height: int):
    """White shapes on black: frame, centre cross, an F (to see mirror and turn), groups of lines."""
    from PIL import Image, ImageDraw
    image = Image.new("L", (width, height), 0)
    d = ImageDraw.Draw(image)
    cx, cy = width // 2, height // 2
    d.rectangle((20, 20, width - 21, height - 21), outline=255, width=4)
    d.rectangle((cx - 150, cy - 1, cx + 149, cy), fill=255)
    d.rectangle((cx - 1, cy - 150, cx, cy + 149), fill=255)
    # Letter F, top left: its stem is at the left and its arms point right.
    x, y = 120, 100
    d.rectangle((x, y, x + 39, y + 259), fill=255)
    d.rectangle((x, y, x + 179, y + 39), fill=255)
    d.rectangle((x, y + 110, x + 129, y + 149), fill=255)
    # Five lines of each width. Vertical lines left of the centre, horizontal lines right of it.
    x = cx - 700
    for w in BARS:
        for i in range(5):
            d.rectangle((x + 2 * i * w, cy - 300, x + 2 * i * w + w - 1, cy - 101), fill=255)
        x += 10 * w + 40
    y = cy - 400
    for w in BARS:
        for i in range(5):
            d.rectangle((cx + 300, y + 2 * i * w, cx + 499, y + 2 * i * w + w - 1), fill=255)
        y += 10 * w + 40
    # Squares of 100, 50 and 25 mirrors below the centre, for the size check.
    x = cx - 200
    for s in (100, 50, 25):
        d.rectangle((x, cy + 250, x + s - 1, cy + 250 + s - 1), fill=255)
        x += s + 60
    return image


def find_screen(wait: float):
    from AppKit import NSScreen
    end = time.time() + wait
    while True:
        for screen in NSScreen.screens():
            if NAME in screen.localizedName():
                return screen
        if time.time() >= end:
            sys.exit('The Mac does not see the projector display ("DLP PICO 4K"). '
                     "Connect HDMI, connect the power and push the switch to on.")
        time.sleep(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Show a picture on the projector.")
    parser.add_argument("--white", action="store_true")
    parser.add_argument("--black", action="store_true")
    parser.add_argument("--image")
    parser.add_argument("--save")
    parser.add_argument("--wait", type=float, default=0.0, help="seconds to wait for the projector")
    args = parser.parse_args()
    if args.save:
        test_pattern(1920, 1080).save(args.save)
        print("saved", args.save)
        return

    from AppKit import (NSApplication, NSApplicationActivationPolicyAccessory, NSBackingStoreBuffered, NSColor,
                        NSImage, NSImageScaleNone, NSImageView, NSScreen, NSScreenSaverWindowLevel, NSWindow,
                        NSWindowStyleMaskBorderless)
    from Foundation import NSData, NSMakeRect, NSMakeSize, NSTimer
    from PIL import Image

    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)
    screen = find_screen(args.wait)
    frame = screen.frame()
    width, height = int(frame.size.width), int(frame.size.height)
    window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
        frame, NSWindowStyleMaskBorderless, NSBackingStoreBuffered, False)
    window.setLevel_(NSScreenSaverWindowLevel)
    window.setIgnoresMouseEvents_(True)
    window.setBackgroundColor_(NSColor.whiteColor() if args.white else NSColor.blackColor())
    if not (args.white or args.black):
        if args.image:
            picture = Image.open(args.image).convert("L")
            image = Image.new("L", (width, height), 0)
            image.paste(picture, ((width - picture.width) // 2, (height - picture.height) // 2))
        else:
            image = test_pattern(width, height)
        data = io.BytesIO()
        image.save(data, "PNG")
        ns_image = NSImage.alloc().initWithData_(NSData.dataWithBytes_length_(data.getvalue(), len(data.getvalue())))
        ns_image.setSize_(NSMakeSize(width, height))     # 1 picture pixel = 1 display pixel
        view = NSImageView.alloc().initWithFrame_(NSMakeRect(0, 0, width, height))
        view.setImageScaling_(NSImageScaleNone)
        view.setImage_(ns_image)
        window.setContentView_(view)
    window.setFrame_display_(frame, True)
    window.orderFrontRegardless()
    print(f"picture is on {screen.localizedName()}, {width} x {height}. Stop with Ctrl+C.", flush=True)

    signal.signal(signal.SIGINT, lambda *_: app.terminate_(None))
    signal.signal(signal.SIGTERM, lambda *_: app.terminate_(None))

    def watch(_timer):
        # If the projector goes off, macOS moves the window to the laptop screen, where it covers
        # everything. Thus the program stops when the projector display is not there.
        if not any(NAME in s.localizedName() for s in NSScreen.screens()):
            window.orderOut_(None)
            app.terminate_(None)

    NSTimer.scheduledTimerWithTimeInterval_repeats_block_(0.25, True, watch)   # also lets Python see Ctrl+C
    app.run()


if __name__ == "__main__":
    main()
