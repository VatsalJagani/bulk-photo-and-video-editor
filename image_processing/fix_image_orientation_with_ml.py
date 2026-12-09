# Reference - https://github.com/ternaus/check_orientation
import threading

from image_processing.base_processor import ImagesProcessor, open_upright, save_image

# The model's output index -> degrees to turn the photo (counter-clockwise).
ROTATION_FOR_PREDICTION = {0: 0, 1: 270, 2: 180, 3: 90}

_model = None
_transform = None
_lock = threading.Lock()


def _load_model():
    """Load the orientation model once, on first use.

    Loading takes several seconds and needs PyTorch, so the app only pays
    for it when someone actually uses AI rotation.
    """
    global _model, _transform
    with _lock:
        if _model is None:
            import albumentations as albu
            from check_orientation.pre_trained_models import create_model

            model = create_model("swsl_resnext50_32x4d")
            model.eval()
            _transform = albu.Compose(
                [albu.Resize(height=224, width=224), albu.Normalize(p=1)], p=1
            )
            _model = model
    return _model, _transform


def predict_rotation(img):
    """Return how many degrees *img* must turn to stand upright."""
    import numpy as np
    import torch

    model, transform = _load_model()
    rgb = np.asarray(img.convert("RGB"))
    tensor = torch.from_numpy(
        np.ascontiguousarray(np.transpose(transform(image=rgb)["image"], (2, 0, 1)))
    )
    with torch.no_grad():
        prediction = model(tensor.unsqueeze(0)).numpy()[0]
    return ROTATION_FOR_PREDICTION[int(np.argmax(prediction))]


class AiBasedImageRotationProcessor(ImagesProcessor):
    def process(self):
        _load_model()  # fail fast, before touching any photo
        return super().process()

    def process_image(self, image_path):
        # Judge and rotate the photo as it is shown on screen, so the
        # camera's own rotation flag and the model agree.
        img, exif = open_upright(image_path)
        angle = predict_rotation(img)
        self.logger.info("%s -> %s degrees", image_path, angle)
        if angle == 0:
            return False
        save_image(image_path, img.rotate(angle, expand=True), exif)
        return True
