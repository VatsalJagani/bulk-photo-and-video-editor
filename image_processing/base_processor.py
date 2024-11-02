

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
