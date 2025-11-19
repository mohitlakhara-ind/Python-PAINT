from tkinter import *
from tkinter.colorchooser import askcolor
from tkinter import filedialog, messagebox, simpledialog
from tkinter import ttk
from PIL import Image, ImageDraw, ImageGrab
import io

class PaintApp:
    def __init__(self, root):
        self.root = root
        self.root.title("cracked4 - Mohit lakhara Paint app")
        self.root.geometry("1200x750")
        self.root.minsize(800, 600)
        
        # Modern color scheme
        self.bg_color = "#2b2d31"
        self.toolbar_color = "#1e1f22"
        self.accent_color = "#5865f2"
        
        # Variables
        self.brush_color = "#000000"
        self.fill_color = None
        self.brush_size = 5
        self.eraser_on = False
        self.current_tool = "brush"
        self.start_x = None
        self.start_y = None
        self.drawn_items = []
        self.redo_stack = []
        self.temp_item = None
        self.bg_img = None
        self.grid_visible = False
        self.zoom_level = 1.0
        self.recent_colors = ["#000000", "#FF0000", "#00FF00", "#0000FF", "#FFFF00"]
        
        # Configure root
        self.root.configure(bg=self.bg_color)
        
        # UI Setup
        self.create_menu_bar()
        self.create_toolbar()
        self.create_side_panel()
        self.create_canvas_frame()
        self.create_status_bar()
        
        # Keyboard Shortcuts
        self.setup_shortcuts()
        
        # Window resize handler
        self.root.bind("<Configure>", self.on_window_resize)

    # ------------------------------- MENU BAR -------------------------------
    
    def create_menu_bar(self):
        menubar = Menu(self.root)
        self.root.config(menu=menubar)
        
        # File Menu
        file_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New Canvas", command=self.new_canvas, accelerator="Ctrl+N")
        file_menu.add_command(label="Open Image", command=self.load_image, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_canvas, accelerator="Ctrl+S")
        file_menu.add_command(label="Save As...", command=self.save_as_canvas)
        file_menu.add_separator()
        file_menu.add_command(label="Export as PNG", command=lambda: self.export_canvas("png"))
        file_menu.add_command(label="Export as JPG", command=lambda: self.export_canvas("jpg"))
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Edit Menu
        edit_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Clear Canvas", command=self.clear_canvas, accelerator="Ctrl+D")
        edit_menu.add_command(label="Select All", command=self.select_all)
        
        # View Menu
        view_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Toggle Grid", command=self.toggle_grid, accelerator="Ctrl+G")
        view_menu.add_command(label="Zoom In", command=self.zoom_in, accelerator="Ctrl++")
        view_menu.add_command(label="Zoom Out", command=self.zoom_out, accelerator="Ctrl+-")
        view_menu.add_command(label="Reset Zoom", command=self.reset_zoom, accelerator="Ctrl+0")
        view_menu.add_separator()
        view_menu.add_checkbutton(label="Fullscreen", command=self.toggle_fullscreen, accelerator="F11")
        
        # Tools Menu
        tools_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Brush", command=self.use_brush, accelerator="B")
        tools_menu.add_command(label="Eraser", command=self.use_eraser, accelerator="E")
        tools_menu.add_command(label="Text", command=self.use_text_tool, accelerator="T")
        tools_menu.add_command(label="Spray Paint", command=lambda: self.set_tool("spray"))
        tools_menu.add_separator()
        tools_menu.add_command(label="Rectangle", command=lambda: self.set_tool("rect"), accelerator="R")
        tools_menu.add_command(label="Circle", command=lambda: self.set_tool("oval"), accelerator="C")
        tools_menu.add_command(label="Line", command=lambda: self.set_tool("line"), accelerator="L")
        tools_menu.add_command(label="Polygon", command=lambda: self.set_tool("polygon"))
        
        # Help Menu
        help_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Shortcuts", command=self.show_shortcuts)
        help_menu.add_command(label="About", command=self.show_about)

    # ------------------------------- TOOLBAR -------------------------------

    def create_toolbar(self):
        toolbar = Frame(self.root, bg=self.toolbar_color, height=80)
        toolbar.pack(fill=X, side=TOP)
        toolbar.pack_propagate(False)
        
        # Tool buttons with icons (using Unicode symbols)
        tools_frame = Frame(toolbar, bg=self.toolbar_color)
        tools_frame.pack(side=LEFT, padx=10, pady=10)
        
        self.tool_buttons = {}
        tools = [
            ("✏️", "brush", "Brush (B)"),
            ("🧹", "eraser", "Eraser (E)"),
            ("A", "text", "Text (T)"),
            ("◼️", "rect", "Rectangle (R)"),
            ("⭕", "oval", "Circle (C)"),
            ("📏", "line", "Line (L)"),
            ("🔺", "polygon", "Polygon"),
            ("💧", "spray", "Spray Paint"),
            ("✋", "select", "Select Tool")
        ]
        
        for icon, tool, tooltip in tools:
            btn = Button(tools_frame, text=icon, width=3, height=1,
                        command=lambda t=tool: self.set_tool(t),
                        bg="#313338", fg="white", relief=FLAT,
                        font=("Arial", 12))
            btn.pack(side=LEFT, padx=2)
            self.tool_buttons[tool] = btn
            self.create_tooltip(btn, tooltip)
        
        # Actions frame
        actions_frame = Frame(toolbar, bg=self.toolbar_color)
        actions_frame.pack(side=LEFT, padx=20, pady=10)
        
        Button(actions_frame, text="↶", width=3, command=self.undo,
               bg="#313338", fg="white", relief=FLAT, font=("Arial", 14)).pack(side=LEFT, padx=2)
        Button(actions_frame, text="↷", width=3, command=self.redo,
               bg="#313338", fg="white", relief=FLAT, font=("Arial", 14)).pack(side=LEFT, padx=2)
        Button(actions_frame, text="🗑️", width=3, command=self.clear_canvas,
               bg="#313338", fg="white", relief=FLAT, font=("Arial", 12)).pack(side=LEFT, padx=2)
        
        # Color frame
        color_frame = Frame(toolbar, bg=self.toolbar_color)
        color_frame.pack(side=RIGHT, padx=10, pady=10)
        
        Label(color_frame, text="Color:", bg=self.toolbar_color, fg="white").pack(side=LEFT, padx=5)
        
        self.color_display = Canvas(color_frame, width=40, height=40, bg=self.brush_color,
                                    highlightthickness=2, highlightbackground="white")
        self.color_display.pack(side=LEFT, padx=5)
        self.color_display.bind("<Button-1>", lambda e: self.choose_color())
        
        # Recent colors
        for color in self.recent_colors[:5]:
            c = Canvas(color_frame, width=25, height=25, bg=color, highlightthickness=1)
            c.pack(side=LEFT, padx=2)
            c.bind("<Button-1>", lambda e, col=color: self.set_color(col))

    # ------------------------------- SIDE PANEL -------------------------------

    def create_side_panel(self):
        side_panel = Frame(self.root, bg=self.toolbar_color, width=200)
        side_panel.pack(fill=Y, side=RIGHT)
        side_panel.pack_propagate(False)
        
        Label(side_panel, text="PROPERTIES", bg=self.toolbar_color, fg="white",
              font=("Arial", 12, "bold")).pack(pady=10)
        
        # Brush Size
        Label(side_panel, text="Brush Size:", bg=self.toolbar_color, fg="white").pack(pady=(10, 5))
        self.size_slider = Scale(side_panel, from_=1, to=50, orient=HORIZONTAL,
                                bg=self.toolbar_color, fg="white", highlightthickness=0,
                                troughcolor="#313338", command=self.update_size_display)
        self.size_slider.set(5)
        self.size_slider.pack(fill=X, padx=20)
        
        self.size_label = Label(side_panel, text="5 px", bg=self.toolbar_color, fg="white")
        self.size_label.pack()
        
        # Opacity (for future use)
        Label(side_panel, text="Opacity:", bg=self.toolbar_color, fg="white").pack(pady=(20, 5))
        self.opacity_slider = Scale(side_panel, from_=10, to=100, orient=HORIZONTAL,
                                    bg=self.toolbar_color, fg="white", highlightthickness=0,
                                    troughcolor="#313338")
        self.opacity_slider.set(100)
        self.opacity_slider.pack(fill=X, padx=20)
        
        # Fill option
        self.fill_var = BooleanVar()
        Checkbutton(side_panel, text="Fill Shapes", variable=self.fill_var,
                   bg=self.toolbar_color, fg="white", selectcolor="#313338",
                   command=self.toggle_fill).pack(pady=10)
        
        # Quick Actions
        Label(side_panel, text="QUICK ACTIONS", bg=self.toolbar_color, fg="white",
              font=("Arial", 12, "bold")).pack(pady=(30, 10))
        
        Button(side_panel, text="Load Image", command=self.load_image,
               bg=self.accent_color, fg="white", relief=FLAT, width=15).pack(pady=5)
        Button(side_panel, text="Save Canvas", command=self.save_canvas,
               bg=self.accent_color, fg="white", relief=FLAT, width=15).pack(pady=5)
        Button(side_panel, text="Toggle Grid", command=self.toggle_grid,
               bg="#313338", fg="white", relief=FLAT, width=15).pack(pady=5)
        Button(side_panel, text="Screenshot", command=self.take_screenshot,
               bg="#313338", fg="white", relief=FLAT, width=15).pack(pady=5)

    # ------------------------------- CANVAS -------------------------------

    def create_canvas_frame(self):
        canvas_frame = Frame(self.root, bg=self.bg_color)
        canvas_frame.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        # Scrollbars
        h_scroll = Scrollbar(canvas_frame, orient=HORIZONTAL)
        h_scroll.pack(side=BOTTOM, fill=X)
        
        v_scroll = Scrollbar(canvas_frame, orient=VERTICAL)
        v_scroll.pack(side=RIGHT, fill=Y)
        
        self.canvas = Canvas(canvas_frame, bg="white", cursor="tcross",
                           xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set,
                           scrollregion=(0, 0, 2000, 2000))
        self.canvas.pack(fill=BOTH, expand=True)
        
        h_scroll.config(command=self.canvas.xview)
        v_scroll.config(command=self.canvas.yview)
        
        # Bindings
        self.canvas.bind("<ButtonPress-1>", self.start_draw)
        self.canvas.bind("<B1-Motion>", self.draw)
        self.canvas.bind("<ButtonRelease-1>", self.end_draw)
        self.canvas.bind("<Motion>", self.update_cursor_position)
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)

    # ------------------------------- STATUS BAR -------------------------------

    def create_status_bar(self):
        status_bar = Frame(self.root, bg=self.toolbar_color, height=25)
        status_bar.pack(fill=X, side=BOTTOM)
        
        self.status_label = Label(status_bar, text="Ready", bg=self.toolbar_color,
                                 fg="white", anchor=W)
        self.status_label.pack(side=LEFT, padx=10)
        
        self.coord_label = Label(status_bar, text="X: 0, Y: 0", bg=self.toolbar_color,
                                fg="white", anchor=E)
        self.coord_label.pack(side=RIGHT, padx=10)
        
        self.zoom_label = Label(status_bar, text="Zoom: 100%", bg=self.toolbar_color,
                               fg="white")
        self.zoom_label.pack(side=RIGHT, padx=20)

    # ------------------------------- TOOL FUNCTIONS -------------------------------

    def use_brush(self):
        self.eraser_on = False
        self.set_tool("brush")

    def use_eraser(self):
        self.eraser_on = True
        self.set_tool("brush")

    def use_text_tool(self):
        self.set_tool("text")

    def set_tool(self, tool):
        self.current_tool = tool
        if tool != "brush":
            self.eraser_on = False
        
        # Update button styles
        for t, btn in self.tool_buttons.items():
            if t == tool:
                btn.config(bg=self.accent_color)
            else:
                btn.config(bg="#313338")
        
        self.status_label.config(text=f"Tool: {tool.capitalize()}")

    def choose_color(self):
        color = askcolor(color=self.brush_color)[1]
        if color:
            self.set_color(color)

    def set_color(self, color):
        self.brush_color = color
        self.color_display.config(bg=color)
        self.eraser_on = False
        
        # Add to recent colors
        if color not in self.recent_colors:
            self.recent_colors.insert(0, color)
            self.recent_colors = self.recent_colors[:5]
            self.create_toolbar()  # Refresh to show new color

    def toggle_fill(self):
        self.fill_color = self.brush_color if self.fill_var.get() else None

    # ------------------------------- DRAWING LOGIC -------------------------------

    def start_draw(self, event):
        self.start_x = self.canvas.canvasx(event.x)
        self.start_y = self.canvas.canvasy(event.y)
        self.redo_stack.clear()

    def draw(self, event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        size = self.size_slider.get()

        if self.current_tool == "brush":
            color = "white" if self.eraser_on else self.brush_color
            item = self.canvas.create_line(
                self.start_x, self.start_y, x, y,
                fill=color, width=size, capstyle=ROUND, smooth=True
            )
            self.drawn_items.append(item)
            self.start_x, self.start_y = x, y

        elif self.current_tool == "spray":
            import random
            color = self.brush_color
            for _ in range(20):
                rx = x + random.randint(-size, size)
                ry = y + random.randint(-size, size)
                item = self.canvas.create_oval(rx, ry, rx+1, ry+1, fill=color, outline=color)
                self.drawn_items.append(item)

        elif self.current_tool in ("rect", "oval", "line"):
            self.canvas.delete("preview")
            if self.current_tool == "rect":
                self.canvas.create_rectangle(
                    self.start_x, self.start_y, x, y,
                    outline=self.brush_color, width=size,
                    fill=self.fill_color if self.fill_var.get() else "",
                    tag="preview"
                )
            elif self.current_tool == "oval":
                self.canvas.create_oval(
                    self.start_x, self.start_y, x, y,
                    outline=self.brush_color, width=size,
                    fill=self.fill_color if self.fill_var.get() else "",
                    tag="preview"
                )
            elif self.current_tool == "line":
                self.canvas.create_line(
                    self.start_x, self.start_y, x, y,
                    fill=self.brush_color, width=size, tag="preview"
                )

    def end_draw(self, event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        size = self.size_slider.get()

        self.canvas.delete("preview")

        if self.current_tool == "text":
            text = simpledialog.askstring("Text Input", "Enter text:")
            if text:
                item = self.canvas.create_text(
                    x, y, text=text, font=("Arial", size + 8),
                    fill=self.brush_color, anchor=NW
                )
                self.drawn_items.append(item)
            return

        if self.current_tool == "rect":
            item = self.canvas.create_rectangle(
                self.start_x, self.start_y, x, y,
                outline=self.brush_color, width=size,
                fill=self.fill_color if self.fill_var.get() else ""
            )
        elif self.current_tool == "oval":
            item = self.canvas.create_oval(
                self.start_x, self.start_y, x, y,
                outline=self.brush_color, width=size,
                fill=self.fill_color if self.fill_var.get() else ""
            )
        elif self.current_tool == "line":
            item = self.canvas.create_line(
                self.start_x, self.start_y, x, y,
                fill=self.brush_color, width=size
            )
        elif self.current_tool in ("brush", "spray"):
            return
        else:
            return

        self.drawn_items.append(item)

    # ------------------------------- ACTIONS -------------------------------

    def clear_canvas(self):
        if messagebox.askyesno("Clear Canvas", "Are you sure you want to clear the canvas?"):
            self.canvas.delete("all")
            self.drawn_items.clear()
            self.redo_stack.clear()
            self.status_label.config(text="Canvas cleared")

    def new_canvas(self):
        self.clear_canvas()

    def undo(self):
        if self.drawn_items:
            item = self.drawn_items.pop()
            self.canvas.delete(item)
            self.redo_stack.append(item)
            self.status_label.config(text="Undo")

    def redo(self):
        if self.redo_stack:
            item = self.redo_stack.pop()
            self.canvas.itemconfig(item, state="normal")
            self.drawn_items.append(item)
            self.status_label.config(text="Redo")

    def select_all(self):
        messagebox.showinfo("Select All", "Select All functionality coming soon!")

    # ------------------------------- FILE OPERATIONS -------------------------------

    def load_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"), ("All files", "*.*")]
        )
        if not file_path:
            return

        try:
            img = Image.open(file_path)
            self.bg_img = ImageTk.PhotoImage(img)
            self.canvas.create_image(0, 0, anchor=NW, image=self.bg_img, tags="background")
            self.canvas.tag_lower("background")
            self.status_label.config(text=f"Loaded: {file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image: {str(e)}")

    def save_canvas(self):
        self.export_canvas("png")

    def save_as_canvas(self):
        self.export_canvas("png")

    def export_canvas(self, format_type):
        file_path = filedialog.asksaveasfilename(
            defaultextension=f".{format_type}",
            filetypes=[(f"{format_type.upper()} files", f"*.{format_type}"), ("All files", "*.*")]
        )
        if not file_path:
            return

        try:
            # Get canvas bounds
            x = self.root.winfo_rootx() + self.canvas.winfo_x()
            y = self.root.winfo_rooty() + self.canvas.winfo_y()
            x1 = x + self.canvas.winfo_width()
            y1 = y + self.canvas.winfo_height()
            
            # Capture the canvas
            ImageGrab.grab(bbox=(x, y, x1, y1)).save(file_path)
            self.status_label.config(text=f"Saved: {file_path}")
            messagebox.showinfo("Success", f"Canvas saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save canvas: {str(e)}")

    def take_screenshot(self):
        self.export_canvas("png")

    # ------------------------------- VIEW OPTIONS -------------------------------

    def toggle_grid(self):
        if self.grid_visible:
            self.canvas.delete("grid")
            self.grid_visible = False
        else:
            self.draw_grid()
            self.grid_visible = True

    def draw_grid(self):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        
        for i in range(0, w, 50):
            self.canvas.create_line(i, 0, i, h, fill="#e0e0e0", tags="grid")
        for i in range(0, h, 50):
            self.canvas.create_line(0, i, w, i, fill="#e0e0e0", tags="grid")
        
        self.canvas.tag_lower("grid")

    def zoom_in(self):
        self.zoom_level *= 1.2
        self.update_zoom()

    def zoom_out(self):
        self.zoom_level /= 1.2
        self.update_zoom()

    def reset_zoom(self):
        self.zoom_level = 1.0
        self.update_zoom()

    def update_zoom(self):
        self.canvas.scale("all", 0, 0, self.zoom_level / (self.zoom_level * 1.2), 
                         self.zoom_level / (self.zoom_level * 1.2))
        self.zoom_label.config(text=f"Zoom: {int(self.zoom_level * 100)}%")

    def toggle_fullscreen(self):
        current = self.root.attributes('-fullscreen')
        self.root.attributes('-fullscreen', not current)

    # ------------------------------- SHORTCUTS & HELPERS -------------------------------

    def setup_shortcuts(self):
        self.root.bind("<Control-z>", lambda e: self.undo())
        self.root.bind("<Control-y>", lambda e: self.redo())
        self.root.bind("<Control-s>", lambda e: self.save_canvas())
        self.root.bind("<Control-o>", lambda e: self.load_image())
        self.root.bind("<Control-n>", lambda e: self.new_canvas())
        self.root.bind("<Control-d>", lambda e: self.clear_canvas())
        self.root.bind("<Control-g>", lambda e: self.toggle_grid())
        self.root.bind("<Control-plus>", lambda e: self.zoom_in())
        self.root.bind("<Control-minus>", lambda e: self.zoom_out())
        self.root.bind("<Control-0>", lambda e: self.reset_zoom())
        self.root.bind("<F11>", lambda e: self.toggle_fullscreen())
        
        # Tool shortcuts
        self.root.bind("b", lambda e: self.use_brush())
        self.root.bind("e", lambda e: self.use_eraser())
        self.root.bind("t", lambda e: self.use_text_tool())
        self.root.bind("r", lambda e: self.set_tool("rect"))
        self.root.bind("c", lambda e: self.set_tool("oval"))
        self.root.bind("l", lambda e: self.set_tool("line"))

    def update_cursor_position(self, event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        self.coord_label.config(text=f"X: {int(x)}, Y: {int(y)}")

    def update_size_display(self, val):
        self.size_label.config(text=f"{int(float(val))} px")

    def on_mousewheel(self, event):
        if event.state & 0x0004:  # Ctrl is pressed
            if event.delta > 0:
                self.zoom_in()
            else:
                self.zoom_out()

    def on_window_resize(self, event):
        if self.grid_visible:
            self.canvas.delete("grid")
            self.draw_grid()

    def create_tooltip(self, widget, text):
        def show_tooltip(event):
            tooltip = Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = Label(tooltip, text=text, background="yellow", relief=SOLID, borderwidth=1)
            label.pack()
            widget.tooltip = tooltip
        
        def hide_tooltip(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
        
        widget.bind("<Enter>", show_tooltip)
        widget.bind("<Leave>", hide_tooltip)

    def show_shortcuts(self):
        shortcuts = """
        Keyboard Shortcuts:
        
        Ctrl+N - New Canvas
        Ctrl+O - Open Image
        Ctrl+S - Save Canvas
        Ctrl+Z - Undo
        Ctrl+Y - Redo
        Ctrl+D - Clear Canvas
        Ctrl+G - Toggle Grid
        Ctrl+/+ - Zoom In
        Ctrl+- - Zoom Out
        Ctrl+0 - Reset Zoom
        F11 - Fullscreen
        
        B - Brush Tool
        E - Eraser Tool
        T - Text Tool
        R - Rectangle Tool
        C - Circle Tool
        L - Line Tool
        """
        messagebox.showinfo("Keyboard Shortcuts", shortcuts)

    def show_about(self):
        about_text = """
        CoderCool Paint Pro
        Avni Edition
        
        Version 2.0
        
        A modern, feature-rich painting application
        with professional tools and intuitive interface.
        
        Created with Python & Tkinter
        """
        messagebox.showinfo("About", about_text)

# ------------------------------- RUN APP -------------------------------

if __name__ == "__main__":
    root = Tk()
    app = PaintApp(root)
    root.mainloop()