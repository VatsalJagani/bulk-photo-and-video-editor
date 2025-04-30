import time


class ImagesProcessor:
    def __init__(self, logger, images, progress_bar_var=0, progress_label_var="", result=[None, None]):
        self.logger = logger

        self.images = images
        self.total_no_of_images = len(images)

        self.progress_bar_var = progress_bar_var
        self.progress_label_var = progress_label_var
        self.i = 0

        self.result = result


    def increment_progress_var(self):
        self.i += 1
        self.progress_bar_var.set(self.i / self.total_no_of_images * 100)
        self.progress_label_var.set(f"{self.i} / {self.total_no_of_images}")


    def resave_image(self, image_path, updated_img_obj, original_img_obj, exif_dict=None):
        original_img_obj.close()
        time.sleep(0.2)  # Delay as sometimes it takes a bit for Windows/OS to release the image

        # Save the updated image to the original file
        updated_img_obj.save(image_path, quality=100, exif=exif_dict)
        updated_img_obj.close()
