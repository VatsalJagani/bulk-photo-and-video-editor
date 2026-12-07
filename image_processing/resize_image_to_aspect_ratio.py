from PIL import Image

from image_processing.base_processor import ImagesProcessor, open_upright, save_image

RESIZE_STRATEGY_CROP = "RESIZE_STRATEGY_CROP"
RESIZE_STRATEGY_BLANK_SIDES = "RESIZE_STRATEGY_BLANK_SIDES"
RESIZE_STRATEGY_STRETCH = "RESIZE_STRATEGY_STRETCH"


class ResizeImageToAspectRatioProcessor(ImagesProcessor):
    def process_image(
        self,
        image_path,
        target_size,
        resize_strategy=RESIZE_STRATEGY_CROP,
        match_exact_size=False,
        handle_horizontal_vertical_gracefully=True,
    ):
        img, exif = open_upright(image_path)
        resized = resize_to_aspect_ratio(
            img,
            target_size,
            resize_strategy,
            match_exact_size,
            handle_horizontal_vertical_gracefully,
        )
        if resized is None:
            return False
        save_image(image_path, resized, exif)
        return True


def resize_to_aspect_ratio(
    img,
    target_size,
    resize_strategy=RESIZE_STRATEGY_CROP,
    match_exact_size=False,
    handle_horizontal_vertical_gracefully=True,
):
    """Return *img* changed to the aspect ratio of *target_size*.

    Returns ``None`` when nothing needs to change. With
    *handle_horizontal_vertical_gracefully*, a portrait photo gets the
    portrait version of a landscape target, and the other way round.
    """
    original_width, original_height = img.size
    target_width, target_height = target_size

    if handle_horizontal_vertical_gracefully and (
        (target_width > target_height and original_width < original_height)
        or (target_width < target_height and original_width > original_height)
    ):
        target_width, target_height = target_height, target_width

    # Compare ratios with integers, so 1920x1080 and 3840x2160 count as equal.
    same_ratio = original_width * target_height == original_height * target_width

    if same_ratio:
        if not match_exact_size or (original_width, original_height) == (
            target_width,
            target_height,
        ):
            return None
        resized = img
    else:
        target_ratio = target_width / target_height
        original_ratio = original_width / original_height

        if resize_strategy == RESIZE_STRATEGY_STRETCH:
            new_width = original_width
            new_height = max(1, round(new_width / target_ratio))
            resized = img.resize((new_width, new_height), Image.LANCZOS)

        elif resize_strategy == RESIZE_STRATEGY_CROP:
            if original_ratio > target_ratio:
                # Wider than wanted: trim both sides equally.
                new_width = max(1, round(original_height * target_ratio))
                left = (original_width - new_width) // 2
                resized = img.crop((left, 0, left + new_width, original_height))
            else:
                # Taller than wanted: trim top and bottom equally.
                new_height = max(1, round(original_width / target_ratio))
                top = (original_height - new_height) // 2
                resized = img.crop((0, top, original_width, top + new_height))

        elif resize_strategy == RESIZE_STRATEGY_BLANK_SIDES:
            # Keep the whole photo and pad it out to the new shape.
            if original_ratio > target_ratio:
                canvas_size = (
                    original_width,
                    max(1, round(original_width / target_ratio)),
                )
            else:
                canvas_size = (
                    max(1, round(original_height * target_ratio)),
                    original_height,
                )
            resized = _pad(img, canvas_size)

        else:
            raise ValueError(f"Unknown resize strategy: {resize_strategy}")

    if match_exact_size:
        resized = resized.resize((target_width, target_height), Image.LANCZOS)
    return resized


def _pad(img, canvas_size):
    """Centre *img* on a blank canvas: black for photos, clear for PNGs."""
    has_alpha = img.mode in ("RGBA", "LA") or "transparency" in img.info
    mode = "RGBA" if has_alpha else "RGB"
    fill = (0, 0, 0, 0) if has_alpha else (0, 0, 0)
    canvas = Image.new(mode, canvas_size, fill)
    offset = (
        (canvas_size[0] - img.width) // 2,
        (canvas_size[1] - img.height) // 2,
    )
    canvas.paste(img.convert(mode), offset)
    return canvas
