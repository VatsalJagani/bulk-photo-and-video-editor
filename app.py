import tkinter as tk
from tkinterdnd2 import TkinterDnD, DND_FILES

import logger_manager
logger = logger_manager.setup_logging("app")
logger.info("App Started.")


root = TkinterDnD.Tk()
root.title('Bulk Photo Modification')
root.geometry('600x600')
root.config(bg='#fcba03')


folder_path = tk.StringVar()   # Folder path

info_msg = tk.StringVar()   # Success msg
success_msg = tk.StringVar()   # Success msg
failure_msg = tk.StringVar()   # Failure msg

resize_aspect_ratio_var = tk.StringVar()  # aspect ratio / width-height input


def drag_and_drop(event):
    global folder_path
    folder_path.set(event.data)
    print(f"folder path - {event.data}")


# Photos bulk change options
def photos_resize():
    info_msg.set(f"Resizing photos - {folder_path.get()}")

def photos_ai_rotate():
    info_msg.set(f"Rotating photos - {folder_path.get()}")

def photos_horizontal_vertical_separate():
    info_msg.set(f"Separating horizontal and vertical photos - {folder_path.get()}")


tk.Label(root, text='Selected Path of the Folder', bg='#fcba03').pack(anchor=tk.NW, padx=10)
tk.Label(root, textvariable=folder_path, bg='#aa9999').pack(anchor=tk.NW, padx=10)


# Create a LabelFrame with a fixed height
lframe = tk.LabelFrame(root, text='', bg='#fcba03', height=80)
lframe.pack(fill=tk.X, padx=10, pady=10)

# Create a Label with dynamic width and fixed height
d_box = tk.Label(
    lframe,
    bg='#fcba03',
    text='Drag and Drop the folder with Photos here',
    height=5,  # Set height in terms of text lines
    anchor='center'  # Center the text vertically
)
d_box.pack(fill=tk.X)  # Fill the width of the LabelFrame

# Fix the height of the LabelFrame in terms of pixels
lframe.update_idletasks()  # Ensure the LabelFrame has updated dimensions
lframe.config(height=d_box.winfo_reqheight())  # Set the LabelFrame height based on the Label


lframe.drop_target_register(DND_FILES)
lframe.dnd_bind('<<Drop>>', drag_and_drop)


# Success and Failure Messages
tk.Label(root, textvariable=info_msg, bg='#aa9999').pack(anchor=tk.NW, padx=10)
tk.Label(root, textvariable=success_msg, bg='#009900').pack(anchor=tk.NW, padx=10)
tk.Label(root, textvariable=failure_msg, bg='#990000').pack(anchor=tk.NW, padx=10)



# AI Rotate Photo
ai_rotate_frame = tk.Frame(root)
ai_rotate_frame.pack(padx=10, pady=10)

ai_rotate_button = tk.Button(ai_rotate_frame, text="AI based Photo Rotate", command=photos_ai_rotate)
ai_rotate_button.pack()


# Resize Photo
resize_frame = tk.Frame(root)
resize_frame.pack(padx=10, pady=10)

label = tk.Label(resize_frame, text="Enter Photos Size/Aspect Ratio:")
label.pack(side=tk.LEFT)

resize_input = tk.Entry(resize_frame, textvariable=resize_aspect_ratio_var)
resize_input.pack(side=tk.LEFT)

resize_button = tk.Button(resize_frame, text="Photos Resize", command=photos_resize)
resize_button.pack(side=tk.LEFT, padx=(5, 0))  # Add padding to separate from entry


# Horizontal/vertical separation
horizontal_vertical_frame = tk.Frame(root)
horizontal_vertical_frame.pack(padx=10, pady=10)

horizontal_vertical_separate_button = tk.Button(horizontal_vertical_frame, text="Separate Horizontal & Vertical Photos", command=photos_horizontal_vertical_separate)
horizontal_vertical_separate_button.pack()



logger.info("App UI Loaded.")
root.mainloop()
logger.info("App Exited.")