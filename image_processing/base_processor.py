import os


class ImagesProcessor:
    def __init__(self, logger, images, progress_var=0, result=[None, None]):
        self.logger = logger

        self.images = images
        self.total_no_of_images = len(images)

        self.progress_var = progress_var
        self.i = 0

        self.result = result


    def increment_progress_var(self):
        self.i += 1
        self.progress_var.set(self.i / self.total_no_of_images * 100)


    def resave_image(self, image_path, updated_img_obj):
        # Save the updated image to the new temp file
        base, ext = os.path.splitext(image_path)
        new_image_path = f"{base}_updated{ext}"
        updated_img_obj.save(new_image_path)
        # Rename the file to original name
        os.replace(new_image_path, image_path)
