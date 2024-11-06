import time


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


    def resave_image(self, image_path, updated_img_obj, original_img_obj=None):
        original_img_obj.close()
        time.sleep(0.2)  # Delay as sometimes it takes a bit for Windows/OS to release the image

        # Save the updated image to the original file
        updated_img_obj.save(image_path, quality=100)
        updated_img_obj.close()
