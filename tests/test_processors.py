import logging
import os
from datetime import date

import piexif
import pytest
from PIL import Image

from image_processing.base_processor import (
    EXIF_ORIENTATION,
    list_images,
    open_upright,
    save_image,
)
from image_processing.horizontal_vertical_separate import (
    SeparateHorizontalVerticalImagesProcessor,
)
from image_processing.image_capture_date_change import (
    ImageCapturedDateChangeProcessor,
    parse_date,
)
from image_processing.reduce_image_size import ReduceImageSizeProcessor, reduced_size
from image_processing.resize_image_to_aspect_ratio import (
    RESIZE_STRATEGY_BLANK_SIDES,
    RESIZE_STRATEGY_CROP,
    RESIZE_STRATEGY_STRETCH,
    ResizeImageToAspectRatioProcessor,
)

LOG = logging.getLogger("tests")


def make_jpeg(path, size=(400, 300), color=(200, 30, 30), exif=None):
    img = Image.new("RGB", size, color)
    kwargs = {"exif": exif} if exif else {}
    img.save(path, "JPEG", quality=95, **kwargs)
    return str(path)


def exif_with(date_text="2020:01:02 13:14:15", orientation=None):
    data = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}, "thumbnail": None}
    data["Exif"][piexif.ExifIFD.DateTimeOriginal] = date_text.encode()
    data["Exif"][piexif.ExifIFD.DateTimeDigitized] = date_text.encode()
    data["0th"][piexif.ImageIFD.DateTime] = date_text.encode()
    if orientation:
        data["0th"][piexif.ImageIFD.Orientation] = orientation
    return piexif.dump(data)


def run(processor_cls, images, *args):
    proc = processor_cls(LOG, images)
    proc.run(*args)
    assert proc.error is None
    assert proc.done == proc.total == len(images)
    return proc.result


# ── base helpers ────────────────────────────────────────────────────────────


def test_save_jpeg_without_exif(tmp_path):
    # Pillow raises TypeError for exif=None, which crashed resize and rotate
    # for every photo that had no EXIF block.
    path = make_jpeg(tmp_path / "a.jpg")
    img, exif = open_upright(path)
    assert not exif
    save_image(path, img.resize((100, 75)), exif)
    assert Image.open(path).size == (100, 75)


def test_save_is_atomic_and_leaves_no_temp_files(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg")
    img, exif = open_upright(path)
    save_image(path, img, exif)
    assert os.listdir(tmp_path) == ["a.jpg"]


def test_list_images_filters_and_sorts(tmp_path):
    make_jpeg(tmp_path / "b.JPG")
    make_jpeg(tmp_path / "a.jpeg")
    Image.new("RGBA", (10, 10)).save(tmp_path / "c.png")
    (tmp_path / "notes.txt").write_text("x")
    (tmp_path / ".tmp_leftover.jpg").write_bytes(b"x")
    names = [os.path.basename(p) for p in list_images(str(tmp_path))]
    assert names == ["a.jpeg", "b.JPG", "c.png"]


def test_open_upright_applies_and_clears_orientation(tmp_path):
    # Orientation 6 means "turn 90° clockwise to view".
    path = make_jpeg(tmp_path / "a.jpg", (400, 300), exif=exif_with(orientation=6))
    img, exif = open_upright(path)
    assert img.size == (300, 400)
    assert exif[EXIF_ORIENTATION] == 1


def test_a_broken_photo_is_counted_not_fatal(tmp_path):
    good = make_jpeg(tmp_path / "good.jpg", (400, 300))
    bad = tmp_path / "bad.jpg"
    bad.write_bytes(b"not a jpeg")
    result = run(
        ResizeImageToAspectRatioProcessor,
        [str(bad), good],
        (200, 200),
        RESIZE_STRATEGY_CROP,
    )
    assert result == (1, 0, 1)


def test_unexpected_error_is_reported(tmp_path):
    proc = ReduceImageSizeProcessor(LOG, [make_jpeg(tmp_path / "a.jpg")])
    proc.run(2)  # not a valid factor
    assert proc.result is None
    assert "between 0 and 1" in proc.error


# ── resize ──────────────────────────────────────────────────────────────────


def test_crop_to_ratio(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg", (400, 300))
    assert run(ResizeImageToAspectRatioProcessor, [path], (16, 9)) == (1, 0, 0)
    w, h = Image.open(path).size
    assert w == 400 and abs(w / h - 16 / 9) < 0.01


def test_already_right_ratio_is_untouched(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg", (1600, 900))
    before = os.path.getmtime(path)
    assert run(ResizeImageToAspectRatioProcessor, [path], (16, 9)) == (0, 1, 0)
    assert os.path.getmtime(path) == before


def test_portrait_photo_gets_portrait_size(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg", (300, 500))
    run(ResizeImageToAspectRatioProcessor, [path], (1600, 900), RESIZE_STRATEGY_CROP)
    w, h = Image.open(path).size
    assert h > w and abs(h / w - 16 / 9) < 0.01


def test_blank_sides_pads_without_distorting(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg", (400, 400), color=(0, 200, 0))
    run(
        ResizeImageToAspectRatioProcessor,
        [path],
        (16, 9),
        RESIZE_STRATEGY_BLANK_SIDES,
    )
    img = Image.open(path)
    w, h = img.size
    assert h == 400 and abs(w / h - 16 / 9) < 0.01
    assert img.getpixel((2, 200))[1] < 30  # border
    assert img.getpixel((w // 2, 200))[1] > 170  # original photo, still square


def test_blank_sides_keeps_png_transparency(tmp_path):
    path = tmp_path / "a.png"
    Image.new("RGBA", (200, 200), (0, 0, 255, 255)).save(path)
    run(
        ResizeImageToAspectRatioProcessor,
        [str(path)],
        (2, 1),
        RESIZE_STRATEGY_BLANK_SIDES,
    )
    img = Image.open(path)
    assert img.mode == "RGBA" and img.size == (400, 200)
    assert img.getpixel((5, 100))[3] == 0


def test_stretch_and_exact_size(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg", (400, 300))
    run(
        ResizeImageToAspectRatioProcessor,
        [path],
        (320, 180),
        RESIZE_STRATEGY_STRETCH,
        True,
    )
    assert Image.open(path).size == (320, 180)


def test_resize_keeps_exif_date(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg", (400, 300), exif=exif_with())
    run(ResizeImageToAspectRatioProcessor, [path], (1, 1))
    exif = piexif.load(path)
    assert exif["Exif"][piexif.ExifIFD.DateTimeOriginal] == b"2020:01:02 13:14:15"


# ── reduce ──────────────────────────────────────────────────────────────────


def test_reduce_keeps_shape():
    assert reduced_size((4000, 3000), 0.5) == (2000, 1500)


def test_reduce_never_goes_below_minimum():
    w, h = reduced_size((400, 300), 0.1)
    assert h == 200 and w == 267


def test_reduce_skips_small_photos(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg", (300, 200))
    assert run(ReduceImageSizeProcessor, [path], 0.5) == (0, 1, 0)


def test_reduce_png_keeps_transparency(tmp_path):
    path = tmp_path / "a.png"
    Image.new("RGBA", (800, 600), (0, 0, 0, 0)).save(path)
    assert run(ReduceImageSizeProcessor, [str(path)], 0.5) == (1, 0, 0)
    img = Image.open(path)
    assert img.size == (400, 300) and img.mode == "RGBA"


# ── sort ────────────────────────────────────────────────────────────────────


def test_sort_adds_prefix_once(tmp_path):
    wide = make_jpeg(tmp_path / "wide.jpg", (400, 300))
    tall = make_jpeg(tmp_path / "tall.jpg", (300, 400))
    assert run(SeparateHorizontalVerticalImagesProcessor, [wide, tall]) == (1, 1, 0)
    assert sorted(os.listdir(tmp_path)) == ["h_wide.jpg", "v_tall.jpg"]

    again = list_images(str(tmp_path))
    run(SeparateHorizontalVerticalImagesProcessor, again)
    assert sorted(os.listdir(tmp_path)) == ["h_wide.jpg", "v_tall.jpg"]


def test_sort_uses_exif_orientation(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg", (400, 300), exif=exif_with(orientation=6))
    run(SeparateHorizontalVerticalImagesProcessor, [path])
    assert os.listdir(tmp_path) == ["v_a.jpg"]


def test_sort_never_overwrites(tmp_path):
    make_jpeg(tmp_path / "h_a.jpg", (400, 300), color=(0, 0, 255))
    path = make_jpeg(tmp_path / "a.jpg", (400, 300))
    assert run(SeparateHorizontalVerticalImagesProcessor, [path]) == (0, 0, 1)
    assert sorted(os.listdir(tmp_path)) == ["a.jpg", "h_a.jpg"]


# ── capture date ────────────────────────────────────────────────────────────


def test_parse_date():
    assert parse_date("2026-02-14") == date(2026, 2, 14)
    with pytest.raises(ValueError, match="YYYY-MM-DD"):
        parse_date("14/02/2026")


def test_change_date_keeps_time_and_pixels(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg", exif=exif_with())
    with open(path, "rb") as f:
        before = f.read()
    assert run(ImageCapturedDateChangeProcessor, [path], "2026-02-14") == (1, 0, 0)
    exif = piexif.load(path)
    assert exif["Exif"][piexif.ExifIFD.DateTimeOriginal] == b"2026:02:14 13:14:15"
    assert exif["0th"][piexif.ImageIFD.DateTime] == b"2026:02:14 13:14:15"
    # Only the EXIF block changed, so the compressed image data is identical.
    with open(path, "rb") as f:
        after = f.read()
    assert before[-2000:] == after[-2000:]


def test_change_date_without_exif(tmp_path):
    path = make_jpeg(tmp_path / "a.jpg")
    run(ImageCapturedDateChangeProcessor, [path], date(2026, 2, 14))
    exif = piexif.load(path)
    assert exif["Exif"][piexif.ExifIFD.DateTimeOriginal].startswith(b"2026:02:14")


def test_change_date_skips_png_and_same_date(tmp_path):
    png = tmp_path / "a.png"
    Image.new("RGB", (10, 10)).save(png)
    same = make_jpeg(tmp_path / "b.jpg", exif=exif_with("2026:02:14 09:00:00"))
    result = run(ImageCapturedDateChangeProcessor, [str(png), same], "2026-02-14")
    assert result == (0, 2, 0)


# ── AI rotation (slow, needs PyTorch and a model download) ──────────────────


@pytest.mark.skipif(not os.environ.get("RUN_AI_TESTS"), reason="set RUN_AI_TESTS=1")
def test_ai_rotation_turns_photo_upright(tmp_path):
    from image_processing.fix_image_orientation_with_ml import (
        AiBasedImageRotationProcessor,
    )

    sample = os.path.join(os.path.dirname(__file__), "..", "images")
    photos = [p for p in list_images(sample)][:1]
    if not photos:
        pytest.skip("no sample photo")
    upright = Image.open(photos[0]).convert("RGB")
    path = tmp_path / "turned.jpg"
    upright.rotate(90, expand=True).save(path, "JPEG")

    result = run(AiBasedImageRotationProcessor, [str(path)])
    assert result == (1, 0, 0)
    assert Image.open(path).size == upright.size
