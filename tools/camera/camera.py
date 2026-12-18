# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python"]
# ///
"""See the picture of a ZWO ASI camera (ASI174MM) on the Mac, without the ZWO programs.

The program uses the ZWO camera library, file vendor/zwo/libASICamera2.dylib.
Get it from the "ASI Camera SDK" on https://www.zwoastro.com/software/product-sdk/
(folder lib/mac_arm64 in ASI_linux_mac_SDK). The library needs libusb: brew install libusb

    uv run tools/camera/camera.py info                 (camera and its settings)
    uv run tools/camera/camera.py snap out.png         (save one picture)
    uv run tools/camera/camera.py view                 (live picture in a window)

Options for snap and view: --exposure MILLISECONDS (default 20), --gain NUMBER (default 0).
Keys in the window: + and - change the exposure, ] and [ change the gain, s saves a picture, q quits.
The window shows a sharpness number. It is highest when the picture is in focus; r resets its best value.
"""

from __future__ import annotations

import argparse
import ctypes as C
import sys
import time
from pathlib import Path

LIB = Path(__file__).resolve().parents[2] / "vendor" / "zwo" / "libASICamera2.dylib"

GAIN, EXPOSURE, BANDWIDTH, HIGH_SPEED = 0, 1, 6, 14   # ASI_CONTROL_TYPE in ASICamera2.h
RAW8 = 0                                                 # ASI_IMG_TYPE
ERRORS = ("success", "invalid index", "invalid ID", "invalid control type", "camera closed",
          "camera removed", "invalid path", "invalid file format", "invalid size", "invalid image type",
          "outside of boundary", "timeout", "invalid sequence", "buffer too small", "video mode active",
          "exposure in progress", "general error", "invalid mode", "GPS not supported", "GPS version error",
          "GPS FPGA error", "GPS parameter out of range", "GPS data invalid")


class Info(C.Structure):                                 # ASI_CAMERA_INFO
    _fields_ = [("Name", C.c_char * 64), ("CameraID", C.c_int), ("MaxHeight", C.c_long), ("MaxWidth", C.c_long),
                ("IsColorCam", C.c_int), ("BayerPattern", C.c_int), ("SupportedBins", C.c_int * 16),
                ("SupportedVideoFormat", C.c_int * 8), ("PixelSize", C.c_double), ("MechanicalShutter", C.c_int),
                ("ST4Port", C.c_int), ("IsCoolerCam", C.c_int), ("IsUSB3Host", C.c_int), ("IsUSB3Camera", C.c_int),
                ("ElecPerADU", C.c_float), ("BitDepth", C.c_int), ("IsTriggerCam", C.c_int), ("Unused", C.c_char * 16)]


class Caps(C.Structure):                                 # ASI_CONTROL_CAPS
    _fields_ = [("Name", C.c_char * 64), ("Description", C.c_char * 128), ("MaxValue", C.c_long),
                ("MinValue", C.c_long), ("DefaultValue", C.c_long), ("IsAutoSupported", C.c_int),
                ("IsWritable", C.c_int), ("ControlType", C.c_int), ("Unused", C.c_char * 32)]


class Camera:
    """The first ASI camera on USB, in 8-bit video mode at full size."""

    def __init__(self, exposure_ms: float = 20.0, gain: int = 0):
        if not LIB.exists():
            sys.exit(f"The camera library is not there: {LIB}\nRead the top of this file.")
        self.lib = C.CDLL(str(LIB))
        self.lib.ASIGetSDKVersion.restype = C.c_char_p
        self.lib.ASIGetVideoData.argtypes = [C.c_int, C.c_void_p, C.c_long, C.c_int]
        self.lib.ASISetControlValue.argtypes = [C.c_int, C.c_int, C.c_long, C.c_int]
        if self.lib.ASIGetNumOfConnectedCameras() < 1:
            sys.exit("No ASI camera found. Connect its USB cable.")
        self.info = Info()
        self.check(self.lib.ASIGetCameraProperty(C.byref(self.info), 0), "read the camera properties")
        self.id = self.info.CameraID
        self.check(self.lib.ASIOpenCamera(self.id), "open the camera (is another camera program open?)")
        self.check(self.lib.ASIInitCamera(self.id), "start the camera")
        self.width, self.height = int(self.info.MaxWidth), int(self.info.MaxHeight)
        self.check(self.lib.ASISetROIFormat(self.id, self.width, self.height, 1, RAW8), "set the picture size")
        self.set(BANDWIDTH, 40)                          # 40 % of the USB speed: stable on hubs
        self.exposure_ms, self.gain = exposure_ms, gain
        self.set(EXPOSURE, int(exposure_ms * 1000))
        self.set(GAIN, gain)
        self.buffer = (C.c_ubyte * (self.width * self.height))()
        self.video = False

    def check(self, code: int, what: str) -> None:
        if code:
            name = ERRORS[code] if code < len(ERRORS) else str(code)
            sys.exit(f"The camera library could not {what}: {name}")

    def set(self, control: int, value: int) -> None:
        self.check(self.lib.ASISetControlValue(self.id, control, value, 0), f"set control {control} to {value}")

    def controls(self) -> list[Caps]:
        n = C.c_int()
        self.check(self.lib.ASIGetNumOfControls(self.id, C.byref(n)), "count the controls")
        out = []
        for i in range(n.value):
            caps = Caps()
            self.check(self.lib.ASIGetControlCaps(self.id, i, C.byref(caps)), "read a control")
            out.append(caps)
        return out

    def set_exposure(self, ms: float) -> None:
        self.exposure_ms = min(max(ms, 0.05), 2000.0)
        self.set(EXPOSURE, int(self.exposure_ms * 1000))

    def set_gain(self, gain: int) -> None:
        self.gain = min(max(gain, 0), 400)
        self.set(GAIN, self.gain)

    def frame(self):
        """One picture as a numpy array (height x width, 0 to 255), or None if no picture came in time."""
        import numpy as np
        if not self.video:
            self.check(self.lib.ASIStartVideoCapture(self.id), "start the video")
            self.video = True
        wait = int(self.exposure_ms * 2 + 500)
        if self.lib.ASIGetVideoData(self.id, self.buffer, len(self.buffer), wait):
            return None
        return np.frombuffer(self.buffer, dtype=np.uint8).reshape(self.height, self.width).copy()

    def close(self) -> None:
        if self.video:
            self.lib.ASIStopVideoCapture(self.id)
        self.lib.ASICloseCamera(self.id)


def describe(image) -> str:
    return f"darkest {int(image.min())}, mean {image.mean():.1f}, brightest {int(image.max())} (of 255)"


def sharpness(image) -> float:
    """A number that is highest when the picture is in focus (edge strength of the centre half)."""
    import cv2
    h, w = image.shape
    centre = image[h // 4:3 * h // 4:2, w // 4:3 * w // 4:2]
    return float(cv2.Laplacian(centre, cv2.CV_64F).var())


def cmd_info(args) -> None:
    cam = Camera()
    i = cam.info
    print(f"camera      {i.Name.decode()}")
    print(f"library     {cam.lib.ASIGetSDKVersion().decode()}")
    print(f"picture     {i.MaxWidth} x {i.MaxHeight} pixels, pixel size {i.PixelSize:.2f} um, {i.BitDepth} bit")
    print(f"colour      {'yes' if i.IsColorCam else 'no (monochrome)'}")
    print(f"USB 3       camera {'yes' if i.IsUSB3Camera else 'no'}, connection {'yes' if i.IsUSB3Host else 'no (slower)'}")
    for caps in cam.controls():
        print(f"control     {caps.Name.decode():24s} {caps.MinValue} to {caps.MaxValue}, default {caps.DefaultValue}")
    cam.close()


def cmd_snap(args) -> None:
    import cv2
    cam = Camera(args.exposure, args.gain)
    image = None
    for _ in range(5):                                   # the first pictures can have the old settings
        latest = cam.frame()
        if latest is not None:
            image = latest
    cam.close()
    if image is None:
        sys.exit("No picture came from the camera.")
    cv2.imwrite(args.file, image)
    print(f"saved {args.file}: {image.shape[1]} x {image.shape[0]}, {describe(image)}, sharpness {sharpness(image):.1f}")


UP, DOWN, LEFT, RIGHT = 63232, 63233, 63234, 63235       # arrow keys in an OpenCV window on macOS


def cmd_view(args) -> None:
    import cv2
    cam = Camera(args.exposure, args.gain)
    window = "ASI camera"
    cv2.namedWindow(window, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(window, cam.width // 2, cam.height // 2 + 30)
    count, start, rate, image, best = 0, time.time(), 0.0, None, 0.0
    try:
        while True:
            latest = cam.frame()
            if latest is not None:
                image = latest
                count += 1
                if time.time() - start > 1:
                    rate, count, start = count / (time.time() - start), 0, time.time()
                shown = cv2.cvtColor(image[::2, ::2], cv2.COLOR_GRAY2BGR)
                best = max(best, sharpness(image))
                bar = (f"exposure {cam.exposure_ms:.3g} ms (+ -)  gain {cam.gain} ([ ])  {rate:.0f}/s  "
                       f"brightest {int(image.max())}  SHARPNESS {sharpness(image):.1f} (best {best:.1f}, r resets)  s save  q quit")
                cv2.rectangle(shown, (0, 0), (shown.shape[1], 26), (0, 0, 0), -1)
                cv2.putText(shown, bar, (8, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
                cv2.imshow(window, shown)
            key = cv2.waitKeyEx(1)
            if key in (ord("q"), 27):
                break
            if key in (ord("+"), ord("="), UP):
                cam.set_exposure(cam.exposure_ms * 1.5)
            elif key in (ord("-"), DOWN):
                cam.set_exposure(cam.exposure_ms / 1.5)
            elif key in (ord("]"), RIGHT):
                cam.set_gain(cam.gain + 25)
            elif key in (ord("["), LEFT):
                cam.set_gain(cam.gain - 25)
            elif key == ord("r"):
                best = 0.0
            elif key == ord("s") and image is not None:
                name = time.strftime("camera_%Y%m%d_%H%M%S.png")
                cv2.imwrite(name, image)
                print("saved", name)
            if key == -1 and cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE) < 1:
                break                                    # the user closed the window
    finally:
        cam.close()
        cv2.destroyAllWindows()


def main() -> None:
    parser = argparse.ArgumentParser(description="See the picture of a ZWO ASI camera.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("info").set_defaults(run=cmd_info)
    for name, run in (("snap", cmd_snap), ("view", cmd_view)):
        p = sub.add_parser(name)
        p.add_argument("--exposure", type=float, default=20.0, help="milliseconds")
        p.add_argument("--gain", type=int, default=0)
        if name == "snap":
            p.add_argument("file")
        p.set_defaults(run=run)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
