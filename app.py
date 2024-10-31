import tkinter as tk
from tkinterdnd2 import TkinterDnD, DND_FILES

import logger_manager
logger = logger_manager.setup_logging("app")
logger.info("App Started.")


root = TkinterDnD.Tk()
root.title('Bulk Photo Modification')
root.geometry('800x300')
root.config(bg='#fcba03')


folder_path = tk.StringVar()   # Folder path
info_msg = tk.StringVar()   # Success msg
success_msg = tk.StringVar()   # Success msg
failure_msg = tk.StringVar()   # Failure msg



def drag_and_drop(event):
    global folder_path
    folder_path.set(event.data)
    print(f"folder path - {event.data}")


tk.Label(root, text='Selected Path of the Folder', bg='#fcba03').pack(anchor=tk.NW, padx=10)
tk.Label(root, textvariable=folder_path, bg='#aa9999').pack(anchor=tk.NW, padx=10)


lframe = tk.LabelFrame(root, text='', bg='#fcba03')
d_box = tk.Label(
    lframe, 
    bg='#fcba03',
    text='Drag and Drop the folder with Photos here'
    ).pack(fill=tk.BOTH, expand=True)
lframe.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

lframe.drop_target_register(DND_FILES)
lframe.dnd_bind('<<Drop>>', drag_and_drop)


# Success and Failure Messages
tk.Label(root, textvariable=info_msg, bg='#aa9999').pack(anchor=tk.NW, padx=10)
tk.Label(root, textvariable=success_msg, bg='#009900').pack(anchor=tk.NW, padx=10)
tk.Label(root, textvariable=failure_msg, bg='#990000').pack(anchor=tk.NW, padx=10)


# Photos bulk change options
def photos_resize():
    info_msg.set(f"Resizing photos - {folder_path.get()}")

def photos_rotate():
    info_msg.set(f"Rotating photos - {folder_path.get()}")


button_1 = tk.Button(root, text="Photos Resize", command=photos_resize)
button_1.pack()

button_2 = tk.Button(root, text="Photos AI Rotate", command=photos_rotate)
button_2.pack()


logger.info("App UI Loaded.")
root.mainloop()
logger.info("App Exited.")