import os
import threading
import tkinter as tk
from tkinter import ttk
from tkinterdnd2 import TkinterDnD, DND_FILES

import logger_manager
logger = logger_manager.setup_logging("app")
logger.info("App Started.")


root = TkinterDnD.Tk()
root.title('Bulk Photo Modification')
root.geometry('600x600')
root.config(bg='#f0f0f0')

folder_path = tk.StringVar()   # Folder path
info_msg = tk.StringVar()   # Success msg
success_msg = tk.StringVar()   # Success msg
failure_msg = tk.StringVar()   # Failure msg
resize_aspect_ratio_var = tk.StringVar()  # Aspect ratio / width-height input


def drag_and_drop(event):
    _path = event.data.strip()
    _path = _path.strip("{}")
    folder_path.set(_path)


# Photos bulk change options
def _get_folder_path():
    print("_get_folder_path")
    _path = folder_path.get()
    if not _path:
        info_msg.set("")
        success_msg.set("")
        failure_msg.set("No folder path provided.")
        return

    if not os.path.isdir(_path):
        info_msg.set("")
        success_msg.set("")
        failure_msg.set("Provided path is not a folder.")
        return

    return _path


def _get_images(dir_path):
    return [os.path.join(dir_path, filename) 
            for filename in os.listdir(dir_path)
            if filename.lower().endswith(('.jpg', '.jpeg', '.png'))]


def _process_images_with_progress_bar(dir_path, function, extra_function_args=[]):
    print("_process_images_with_progress_bar")
    images = _get_images(dir_path)

    # Create and display the progress bar
    # TODO - somehow progressbar does not display on the screen, maybe it is behind some other element.
    progress_bar = ttk.Progressbar(root, length=len(images), mode='determinate')
    progress_bar.pack(pady=20)
    progress_bar['value'] = 0

    # Function to update the progress bar
    def update_progress():
        progress_bar['value'] += 1
        root.update_idletasks()  # Update the UI

    def process_images():
        for img in images:
            arg = (img, *extra_function_args)
            function(*arg)  # Call the function with arguments
            update_progress()  # Update the progress bar after processing an image
        
        # After processing all images, remove the progress bar
        progress_bar.pack_forget()

    # Start the image processing in a separate thread
    threading.Thread(target=process_images).start()


def photos_resize():
    print("photos_resize")
    _path = _get_folder_path()
    if not _path:
        return

    info_msg.set(f"Resizing photos in progress - {_path}")
    _process_images_with_progress_bar(_path, abc)
    changed, unchanged = 0, 0
    info_msg.set("")
    failure_msg.set("")
    success_msg.set(f"Successfully resized {changed} images. While no change on {unchanged} images.")


def photos_ai_rotate():
    print("photos_ai_rotate")
    _path = _get_folder_path()
    if not _path:
        return

    info_msg.set(f"AI based photos rotation in progress - {_path}")
    _process_images_with_progress_bar(_path, abc, extra_function_args=["3*4"])
    changed, unchanged = 0, 0
    info_msg.set("")
    failure_msg.set("")
    success_msg.set(f"Successfully AI Rotated {changed} images. While no change on {unchanged} images.")


def photos_horizontal_vertical_separate():
    print("photos_horizontal_vertical_separate")
    _path = _get_folder_path()
    if not _path:
        return

    info_msg.set(f"Separating photos horizontal/vertical in progress - {_path}")
    horizontal, vertical = 0, 0
    _process_images_with_progress_bar(_path, abc)
    info_msg.set("")
    failure_msg.set("")
    success_msg.set(f"Successfully moved {horizontal} images to horizontal and {vertical} images to vertical folder.")


def photos_all_processing():
    print("photos_all_processing")
    _path = _get_folder_path()
    if not _path:
        return
    # TODO
    changed, unchanged = 0, 0
    info_msg.set("")
    failure_msg.set("")
    success_msg.set(f"Successfully processed all images.")



# Header Label
header_label = tk.Label(root, text='Selected Path of the Folder', bg='#f0f0f0', font=('Arial', 12))
header_label.pack(anchor=tk.NW, padx=10, pady=(10, 0))

# Folder Path Display
path_label = tk.Label(root, textvariable=folder_path, bg='#d9edf7', relief=tk.SUNKEN, width=60)
path_label.pack(anchor=tk.NW, padx=(10, 5), pady=(0, 10))

# Create a LabelFrame for drag-and-drop
lframe = tk.LabelFrame(root, text='', bg='#d9edf7', height=80)
lframe.pack(fill=tk.X, padx=10, pady=10)

# Drag-and-Drop Instruction
d_box = tk.Label(lframe, bg='#d9edf7', text='Drag and Drop the folder with Photos here', height=3, anchor='center')
d_box.pack(fill=tk.X, padx=10, pady=10)

# Set up the drag-and-drop functionality
lframe.drop_target_register(DND_FILES)
lframe.dnd_bind('<<Drop>>', drag_and_drop)

# Success and Failure Messages
info_label = tk.Label(root, textvariable=info_msg, bg='#d9edf7', width=60)
info_label.pack(anchor=tk.NW, padx=(10, 5), pady=(5, 0))

success_label = tk.Label(root, textvariable=success_msg, bg='#d4edda', width=60)
success_label.pack(anchor=tk.NW, padx=(10, 5), pady=(5, 0))

failure_label = tk.Label(root, textvariable=failure_msg, bg='#f8d7da', width=60)
failure_label.pack(anchor=tk.NW, padx=(10, 5), pady=(5, 10))


# AI Rotate Photo Button
ai_rotate_frame = tk.Frame(root)
ai_rotate_frame.pack(padx=10, pady=5)

ai_rotate_button = tk.Button(ai_rotate_frame, text="AI based Photo Rotate", command=photos_ai_rotate, bg='#00bfff', fg='black', width=25,
                             highlightbackground='#00bfff', highlightcolor='#00bfff', activebackground='#0099cc')
ai_rotate_button.pack()

# Resize Photo Section
resize_frame = tk.Frame(root)
resize_frame.pack(padx=10, pady=5)

label = tk.Label(resize_frame, text="Enter Photos Size/Aspect Ratio:", bg='#f0f0f0')
label.pack(side=tk.LEFT)

resize_input = tk.Entry(resize_frame, textvariable=resize_aspect_ratio_var, width=20)
resize_input.pack(side=tk.LEFT, padx=(5, 10))

resize_button = tk.Button(resize_frame, text="Photos Resize", command=photos_resize, bg='#00bfff', fg='black',
                             highlightbackground='#00bfff', highlightcolor='#00bfff', activebackground='#0099cc')
resize_button.pack(side=tk.LEFT)

# Horizontal/Vertical Separation Button
horizontal_vertical_frame = tk.Frame(root)
horizontal_vertical_frame.pack(padx=10, pady=5)

horizontal_vertical_separate_button = tk.Button(horizontal_vertical_frame, text="Separate Horizontal & Vertical Photos", command=photos_horizontal_vertical_separate, bg='#00bfff', fg='black', width=40,
                             highlightbackground='#00bfff', highlightcolor='#00bfff', activebackground='#0099cc')
horizontal_vertical_separate_button.pack(pady=5)

# All Processes
all_photo_process_frame = tk.Frame(root)
all_photo_process_frame.pack(padx=10, pady=5)

all_photo_process_button = tk.Button(horizontal_vertical_frame, text="All Photo Processing", command=photos_all_processing, bg='#00bf00', fg='black', width=40,
                             highlightbackground='#00bf00', highlightcolor='#00bf00', activebackground='#009900')
all_photo_process_button.pack(pady=5)




logger.info("App UI Loaded.")
root.mainloop()
logger.info("App Exited.")