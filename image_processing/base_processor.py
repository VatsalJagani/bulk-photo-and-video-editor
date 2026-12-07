import os
import tempfile

from PIL import Image, ImageOps

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png")
EXIF_ORIENTATION = 0x0112


def list_images(dir_path):
    """Return the photos directly inside *dir_path*, sorted by name."""
    dir_path = os.path.normpath(dir_path)
    return sorted(
        os.path.join(dir_path, name)
        for name in os.listdir(dir_path)
        if name.lower().endswith(IMAGE_EXTENSIONS)
        and not name.startswith(".tmp_")
        and os.path.isfile(os.path.join(dir_path, name))
    )


def open_upright(image_path):
    """Open a photo fully into memory, turned the way it is shown on screen.

    Returns ``(image, exif)``. The file is closed again straight away, so it
    can be replaced on Windows too. *exif* keeps every tag (capture date,
    camera, GPS) and resets Orientation, because the pixels are now upright.
    """
    with Image.open(image_path) as src:
        src.load()
        exif = src.getexif()
        img = ImageOps.exif_transpose(src)
        if img is src:
            img = src.copy()
    if EXIF_ORIENTATION in exif:
        exif[EXIF_ORIENTATION] = 1
    return img, exif


def save_image(image_path, img, exif=None):
    """Replace *image_path* with *img*, keeping its EXIF data.

    The new file is written next to the original first and then moved over
    it, so a crash or a full disk never leaves a half-written photo.
    """
    ext = os.path.splitext(image_path)[1].lower()
    options = {}
    if ext in (".jpg", ".jpeg"):
        options["quality"] = 100
        if img.mode not in ("RGB", "L", "CMYK"):
            img = img.convert("RGB")
    if exif is not None and not isinstance(exif, bytes):
        exif = exif.tobytes()
    if exif:
        # Pillow raises on exif=None, so only pass it when there is some.
        options["exif"] = exif

    directory = os.path.dirname(os.path.abspath(image_path))
    fd, tmp_path = tempfile.mkstemp(prefix=".tmp_", suffix=ext, dir=directory)
    os.close(fd)
    try:
        img.save(tmp_path, format=Image.registered_extensions()[ext], **options)
        os.replace(tmp_path, image_path)
    except BaseException:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


class ImagesProcessor:
    """Runs one bulk edit over a list of photos.

    ``run()`` is meant for a worker thread. It never raises: a photo that
    fails is logged and counted, and an unexpected error ends up in
    ``self.error``. The UI reads ``done`` and ``total`` from the main thread
    to draw progress, because Tk must only be touched from that thread.
    """

    def __init__(self, logger, images):
        self.logger = logger
        self.images = list(images)
        self.total = len(self.images)
        self.done = 0
        self.result = None
        self.error = None

    def run(self, *args):
        try:
            self.result = self.process(*args)
        except Exception as exc:  # reported to the user, never lost
            self.logger.exception("Bulk edit failed")
            self.error = str(exc) or exc.__class__.__name__

    def process(self, *args):
        """Apply ``process_image`` to every photo.

        Returns ``(changed, unchanged, failed)``.
        """
        changed = unchanged = failed = 0
        for image_path in self.images:
            try:
                if self.process_image(image_path, *args):
                    changed += 1
                else:
                    unchanged += 1
            except Exception:
                failed += 1
                self.logger.exception("Could not process %s", image_path)
            self.done += 1
        return changed, unchanged, failed

    def process_image(self, image_path, *args):
        raise NotImplementedError
