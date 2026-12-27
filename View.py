import tkinter as tk
import tkinter.ttk as ttk
import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox
import Model
import PIL.ImageTk
import PIL.Image

class MainWindow(tk.Tk):
    """
    Main GUI and Controller class for Molle-Draw.
    Handles layout, rendering, user events, dialogs, and calls Model.MolEngine.
    """

    def __init__(self):
        super().__init__()
        
        self.model = Model.MolEngine()
        self.geometry("1080x680")
        self.minsize(820, 540)
        self.resizable(True, True)
        self.title("Molle-Draw")
        
        #preferences variables
        saved = self.model.settings
        self.searchpreferenceVar = tk.IntVar(value=saved["search_mode"])
        self.langprefVar = tk.StringVar(value=saved["language"])
        self.is_dark_mode = tk.BooleanVar(value=saved["dark_mode"])
        self.atom_numVar = tk.BooleanVar(value=saved["show_atom_numbers"])
        self.CH3_var = tk.BooleanVar(value=saved["show_CH3"])
        self.H_var = tk.BooleanVar(value=saved["show_H"])
        
        #molecule image 
        self.current_pillow_image = None
        self.tk_molecule_image = None
        
        self.current_filepath = None

        # Style and themes
        self.style = ttk.Style(self)
        self.style.theme_use("default")
        
        #item registiration
        self.menu_items = []
        self.layout_items = []
        
        #build layouts
        self.build_menubar()
        self.build_layout()
        self.apply_theme()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        
    ##################################################
    # MENU BAR
    
    def register_menuitem(self, menu: list, key):
        """
        not to lose items when changing the language.
        """
        if menu.index("end") is not None:
            self.menu_items.append((menu, menu.index("end"),key))
        
    
    def build_menubar(self):
        translate = self.model.translations
        self.menubar = tk.Menu(self)
        self.config(menu=self.menubar)

        ### FILE MENU ###
        self.file_menu = tk.Menu(self.menubar,tearoff=0)
        self.file_menu.add_command(label=translate("menu_save"), command=self.on_save)
        self.register_menuitem(self.file_menu, "menu_save")
        
        self.file_menu.add_command(label=translate("menu_save_as"), command= self.on_save_image)
        self.register_menuitem(self.file_menu, "menu_save_as")
        
        self.file_menu.add_separator() #save, save as... / ...
        
        
        #preferences submenu
        self.submenu_preferences = tk.Menu(self.file_menu, tearoff=0)
        self.submenu_preferences.add_command(label=translate("menu_profiles"), command=self.tempfunc)
        self.register_menuitem(self.submenu_preferences, "menu_profiles")
        
        self.submenu_search = tk.Menu(self.submenu_preferences, tearoff=0)
        for val in range(8):
            self.submenu_search.add_radiobutton(label= translate(f"mode_{val}"), variable=self.searchpreferenceVar, value=val, command=self.on_search_mode_change)
            self.register_menuitem(self.submenu_search, f"mode_{val}")
        
        self.submenu_search.add_separator() # {search preferences}... / ...
        self.submenu_search.add_command(label=translate("menu_search_settings"), command=self.tempfunc)
        self.register_menuitem(self.submenu_search, "menu_search_settings")
        
        self.submenu_preferences.add_cascade(label=translate("menu_search_pref"), menu= self.submenu_search)
        self.register_menuitem(self.submenu_preferences, "menu_search_pref")
        
        self.file_menu.add_cascade(label=translate("menu_preferences"), menu= self.submenu_preferences)
        self.register_menuitem(self.file_menu, "menu_preferences")
        #{search preferences}... / . search settings
        
        # for exit to be the lowest option on the file menu
        self.file_menu.add_separator()
        self.file_menu.add_command(label=translate("menu_exit"), command=self.on_close)
        self.register_menuitem(self.file_menu, "menu_exit")
        
        ### SETTİNGS MENU ###
        self.settings_menu = tk.Menu(self.menubar, tearoff=0)
        
        self.settings_menu.add_command(label=translate("menu_open_settings"), command=self.tempfunc)
        self.register_menuitem(self.settings_menu, "menu_open_settings")
        
        self.menubar.add_cascade(label=translate("menu_file"), menu=self.file_menu)
        self.register_menuitem(self.menubar, "menu_file")
        
        ### LANGUAGE MENU ###
        self.language_menu = tk.Menu(self.menubar,tearoff=0)
        self.language_menu.add_radiobutton(label="English", variable=self.langprefVar, value="EN", command=self.on_lang_change)
        self.language_menu.add_radiobutton(label="Türkçe", variable=self.langprefVar, value="TR", command=self.on_lang_change)
        self.language_menu.add_radiobutton(label="Čeština", variable=self.langprefVar, value="CS", command=self.on_lang_change)
        # becasue language change will not change how languages present we do not need to use function register_menuitem
        
        #Add cascades 
        self.menubar.add_cascade(label=translate("menu_settings"), menu=self.settings_menu)
        self.register_menuitem(self.menubar, "menu_settings")
        
        self.menubar.add_cascade(label=translate("menu_language"), menu=self.language_menu)
        self.register_menuitem(self.menubar,"menu_language")
        
    ##################################################
    #WINDOW LAYOUT GRID
    
    def register_layoutitem(self, widget, key, tab=None):
        """
        not to lose items when changing the language.
        """
        self.layout_items.append((widget, key, tab))
    
    def build_layout(self):
        translate = self.model.translations
        
        self.columnconfigure(0, weight=0)  # Left: History sidebar
        self.columnconfigure(1, weight=1)  # Center: Molecule canvas
        self.columnconfigure(2, weight=0)  # Right: Properties & display options

        self.rowconfigure(0, weight=0)     # Row 0: Search bar
        self.rowconfigure(1, weight=3)     # Row 1: Main workspace
        self.rowconfigure(2, weight=1)     # Row 2: terminal window and token breakdown notebook

        ### SEARCH BAR ###
        self.searchBar = ttk.Frame(self, padding=(8,8,8,4))
        self.searchBar.grid(row=0, column=0, columnspan=3, sticky="we") #will stick to either side of the window
        self.searchBar.columnconfigure(0, weight=1)
        
        self.entry = ttk.Entry(self.searchBar, font=("TkDefaultFont", 11))
        self.entry.grid(row=0, column=0, sticky="we", padx=(0,6))
        self.entry.bind("<Return>", self.on_generate_click) #enter keyboard support
        
        #Generate button (to draw the molecule)
        self.generate_button = ttk.Button(self.searchBar,command=self.on_generate_click)
        self.generate_button.grid(row=0, column=1, padx=(0, 4))
        self.generate_button.config(text=translate("btn_generate"))
        self.register_layoutitem(self.generate_button, "btn_generate")
        
        #Clear button
        self.clear_button = ttk.Button(self.searchBar, command=self.on_clear_click)
        self.clear_button.grid(row=0, column=2, padx=(0,4))
        self.clear_button.config(text=translate("btn_clear"))
        self.register_layoutitem(self.clear_button, "btn_clear")

        #homework mode button (will open homework window to get pdfs of names and/or skeletal drawings)
        self.homeworkmode_button = ttk.Button(self.searchBar,command=self.tempfunc)
        self.homeworkmode_button.grid(row=0, column=3, padx=(0, 4))
        self.homeworkmode_button.config(text=translate("btn_homework"))
        self.register_layoutitem(self.homeworkmode_button, "btn_homework")
        
        
        ### HISTORY BOX ###
        
        self.history_frame = ttk.Frame(self,padding=6)
        self.history_frame.grid(row=1, column=0, sticky="ns", padx=(8,4))
        self.history_frame.rowconfigure(0,weight=1)
        
        self.history_listbox = tk.Listbox(self.history_frame, width=24, activestyle="dotbox")
        self.history_listbox.grid(row=0,column=0, sticky="ns")
        self.history_listbox.bind("<<ListboxSelect>>", self.on_history_select)
        
        #scrollbar
        self.history_scroll = ttk.Scrollbar(self.history_frame, orient="vertical", command=self.history_listbox.yview)
        self.history_scroll.grid(row=0, column=1, sticky="ns")
        self.history_listbox.config(yscrollcommand=self.history_scroll.set)
        
        #clear history button
        self.clear_history_button = ttk.Button(self.history_frame,command=self.on_clear_history)
        self.clear_history_button.grid(row=1,column=0, columnspan=2, sticky="ew", pady=(6,0))
        self.clear_history_button.config(text=translate("btn_clear_history"))
        
        ### DRAWING SPACE ###
        self.draw_space = tk.Canvas(self, bg="white", highlightthickness=1, highlightbackground="#cccccc")
        self.draw_space.grid(row=1, column=1, sticky="nswe", padx=4, pady=4)
        self.draw_space.bind("<Configure>", self._on_canvas_resize)
        
        ### QUICK SETTİNGS and PROPERTIES DISPLAY ###
        self.property_frame = ttk.Labelframe(self, padding=8)
        self.property_frame.grid(row=1, column=2, sticky="ns", padx=(4, 8), pady=4)
        self.property_frame.config(text=translate("props_title"))
        
        #formula
        self.formula_title_label = ttk.Label(self.property_frame, font=("TkDefaultFont", 9, "bold"))
        self.formula_title_label.grid(row=0, column=0, sticky="w")
        self.formula_title_label.config(text=translate("lbl_formula"))
        
        self.formula_val_label = ttk.Label(self.property_frame, text="N/A")
        self.formula_val_label.grid(row=1, column=0, sticky="w",pady=(0,6))
        
        #molar mass
        self.mass_label = ttk.Label(self.property_frame, font=("TkDefaultFont", 9, "bold"))
        self.mass_label.grid(row=2, column=0, sticky="w")
        self.mass_label.config(text=translate("lbl_mass"))
        
        self.mass_val_label = ttk.Label(self.property_frame, text="N/A")
        self.mass_val_label.grid(row=3,column=0, sticky="w")
        
        # SMILES:
        self.smiles_title_label = ttk.Label(self.property_frame, font=("TkDefaultFont", 9, "bold"))
        self.smiles_title_label.grid(row=4, column=0, sticky="w")
        self.smiles_title_label.config(text=translate("lbl_smiles"))

        self.smiles_val_label = ttk.Label(self.property_frame, text="N/A")
        self.smiles_val_label.grid(row=5, column=0, sticky="w")

        # resolved tier:
        self.tier_title_label = ttk.Label(self.property_frame, font=("TkDefaultFont", 9, "bold"))
        self.tier_title_label.grid(row=6, column=0, sticky="w")
        self.tier_title_label.config(text=translate("lbl_tier"))

        self.tier_val_label = ttk.Label(self.property_frame, text="N/A")
        self.tier_val_label.grid(row=7, column=0, sticky="w")
        
        ttk.Separator(self.property_frame,orient="horizontal").grid(row=8, column=0,sticky="ew", pady=6)
        
        #check box buttons (quick settings)
        
        #show atom numbers
        self.checkbox_atom_num = ttk.Checkbutton(self.property_frame,variable=self.atom_numVar, command=self.on_render_option_change)
        self.checkbox_atom_num.grid(row=9,column=0,sticky="w",pady=2)
        self.checkbox_atom_num.config(text=translate("opt_atom_num"))
        
        #show terminal CH3
        self.checkbox_show_CH3 = ttk.Checkbutton(self.property_frame,variable=self.CH3_var, command=self.on_render_option_change)
        self.checkbox_show_CH3.grid(row=10,column=0,sticky="w",pady=2)
        self.checkbox_show_CH3.config(text=translate("show_CH3"))
        
        #show explicit H
        self.checkbox_show_H = ttk.Checkbutton(self.property_frame,variable=self.H_var, command=self.on_render_option_change)
        self.checkbox_show_H.grid(row=11,column=0,sticky="w",pady=2)
        self.checkbox_show_H.config(text=translate("show_H"))
        
        #dark mode
        self.checkbox_dark_mode = ttk.Checkbutton(self.property_frame,variable=self.is_dark_mode, command=self.toggle_dark_mode)
        self.checkbox_dark_mode.grid(row=12,column=0,sticky="w",pady=2)
        self.checkbox_dark_mode.config(text=translate("opt_dark_mode"))
        
        ### TERMINAL and TIER BREAKDOWN ###
        
        self.terminal_notebook = ttk.Notebook(self)
        self.terminal_notebook.grid(row=2,column=0,columnspan=3,sticky="nsew", padx=8, pady=(2,4))
        
        self.overview_tab = ttk.Frame(self.terminal_notebook, padding=4)
        self.overview_tab.columnconfigure(0, weight=1)
        self.overview_tab.rowconfigure(0, weight=1)
        self.overview_text = tk.Text(self.overview_tab, height=6, state="disabled", wrap="word")
        self.overview_text.grid(row=0, column=0, sticky="nsew")

        self.tierone_tab = ttk.Frame(self.terminal_notebook, padding=4)
        self.tierone_tab.columnconfigure(0, weight=1)
        self.tierone_tab.rowconfigure(0, weight=1)
        self.tierone_text = tk.Text(self.tierone_tab, height=6, state="disabled", wrap="word")
        self.tierone_text.grid(row=0, column=0, sticky="nsew")
        
        self.pyopsin_tab = ttk.Frame(self.terminal_notebook, padding=4)
        self.pyopsin_tab.columnconfigure(0, weight=1)
        self.pyopsin_tab.rowconfigure(0, weight=1)
        self.pyopsin_text = tk.Text(self.pyopsin_tab, height=6, state="disabled", wrap="word")
        self.pyopsin_text.grid(row=0, column=0, sticky="nsew")
        
        self.pubchempy_tab = ttk.Frame(self.terminal_notebook, padding=4)
        self.pubchempy_tab.columnconfigure(0, weight=1)
        self.pubchempy_tab.rowconfigure(0, weight=1)
        self.pubchempy_text = tk.Text(self.pubchempy_tab, height=6, state="disabled", wrap="word")
        self.pubchempy_text.grid(row=0, column=0, sticky="nsew")
        
        self.terminal_notebook.add(self.overview_tab, text=translate("ntb_overview_tab"))
        self.terminal_notebook.add(self.tierone_tab, text=translate("tab_tier1"))
        self.terminal_notebook.add(self.pyopsin_tab, text=translate("tab_tier2"))
        self.terminal_notebook.add(self.pubchempy_tab, text=translate("tab_tier3"))
        self.register_layoutitem(self.terminal_notebook, "tab_tier3", tab=self.pubchempy_tab)
        
        ### STATUS BAR ??? ### #not sure what to put here but I can put something :)
        status_frame = ttk.Frame(self, padding=(8, 2, 8, 6))
        status_frame.grid(row=3, column=0, columnspan=3, sticky="ew")
        self.status_label = ttk.Label(status_frame, anchor="w")
        self.status_label.pack(fill="x")
        self.status_label.config(text=translate("status_ready"))

        
    ##################################################
    # FUNCTIONALİTY
    
    def apply_theme(self):
        if self.is_dark_mode.get():
            color = {
                "bg": "#1e1e1e",
                "panel": "#252526",
                "fg": "#e0e0e0",
                "hover": "#383838",
                "border": "#444444",
                "trough": "#161616",
                "thumb": "#2e2e30",
            }
        else:
            color = {
                "bg": "#d9d9d9",
                "panel": "#ffffff",
                "fg": "#000000",
                "hover": "#ececec",
                "border": "#a3a3a3",
                "trough": "#c3c3c3",
                "thumb": "#d9d9d9",
            }
            
        self.style.configure(
            ".",
            background=color["bg"],
            foreground=color["fg"],
            troughcolor=color["trough"],
            bordercolor=color["border"],
            lightcolor=color["bg"],
            darkcolor=color["bg"],
            focuscolor=color["border"],
        )

        #styling with stylename configuration in other words ttk items
        self.style.configure("TFrame", background=color["bg"])
        self.style.configure("TLabel", background=color["bg"], foreground=color["fg"])
        self.style.configure("TLabelframe", background=color["bg"], bordercolor=color["border"])
        self.style.configure("TLabelframe.Label", background=color["bg"], foreground=color["fg"])
        self.style.configure("TMenubutton", fieldbackground=color["panel"], foreground=color["fg"])

        self.style.configure(
            "TButton",
            background=color["bg"],
            foreground=color["fg"],
            bordercolor=color["border"],
            lightcolor=color["bg"],
            darkcolor=color["bg"],
        )
        self.style.map(
            "TButton",
            background=[("pressed", color["hover"]), 
                        ("active", color["hover"])],
        )

        self.style.configure(
            "TEntry",
            fieldbackground=color["panel"],
            foreground=color["fg"],
            insertcolor=color["fg"],
            bordercolor=color["border"],
            lightcolor=color["panel"],
            darkcolor=color["panel"],
        )

        self.style.configure("TCheckbutton", background=color["bg"], foreground=color["fg"])
        self.style.map(
            "TCheckbutton",
            background=[("active", color["hover"])],
            indicatorcolor=[("selected", color["fg"]), 
                            ("!selected", color["panel"])],
        )

        self.style.configure("TRadiobutton", background=color["bg"], foreground=color["fg"])
        self.style.map(
            "TRadiobutton",
            background=[("active", color["hover"])],
            indicatorcolor=[("selected", color["fg"]), 
                            ("!selected", color["panel"])],
        )

        self.style.configure(
            "TScrollbar",
            background=color["thumb"],
            troughcolor=color["trough"],
            arrowcolor=color["fg"],
            bordercolor=color["border"],
            lightcolor=color["thumb"],
            darkcolor=color["thumb"],
        )
        self.style.map(
            "TScrollbar",
            background=[("pressed", color["border"]), 
                        ("active", color["hover"])],
            arrowcolor=[("disabled", color["border"])],
        )

        self.style.configure("TNotebook", background=color["bg"], bordercolor=color["border"])
        self.style.configure(
            "TNotebook.Tab",
            background=color["bg"],
            foreground=color["fg"],
            bordercolor=color["border"],
        )
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", color["panel"]), 
                        ("active", color["hover"])],
            foreground=[("selected", color["fg"])],
        )

        # Classic tk widgets
        self.config(bg=color["bg"])
        self.draw_space.config(
            bg=color["panel"],
            highlightbackground=color["border"],
            highlightcolor=color["border"],
        )
        self.history_listbox.config(
            bg=color["panel"],
            fg=color["fg"],
            selectbackground=color["hover"],
            selectforeground=color["fg"],
            highlightbackground=color["border"],
            highlightcolor=color["border"],
        )

        for menu in (
            self.menubar,
            self.file_menu,
            self.submenu_preferences,
            self.submenu_search,
            self.settings_menu,
            self.language_menu,
        ):
            menu.config(
                bg=color["bg"],
                fg=color["fg"],
                activebackground=color["hover"],
                activeforeground=color["fg"],
                selectcolor=color["fg"],
                bd=0,
                activeborderwidth=0,
            )

        for text_box in (
            self.tierone_text,
            self.pyopsin_text,
            self.pubchempy_text,
            self.overview_text,
        ):
            text_box.config(
                bg=color["panel"],
                fg=color["fg"],
                insertbackground=color["fg"],
                selectbackground=color["hover"],
                selectforeground=color["fg"],
                highlightbackground=color["border"],
                highlightcolor=color["border"],
            )
        
    def toggle_dark_mode(self):
        self.model.settings["dark_mode"] = self.is_dark_mode.get()
        self.model.save_settings()
        self.apply_theme()
        
    def apply_language(self):
        translate = self.model.translations

        self.generate_button.config(text=translate("btn_generate"))
        self.clear_button.config(text=translate("btn_clear"))
        self.homeworkmode_button.config(text=translate("btn_homework"))
        self.clear_history_button.config(text=translate("btn_clear_history"))

        self.property_frame.config(text=translate("props_title"))
        self.formula_title_label.config(text=translate("lbl_formula"))
        self.mass_label.config(text=translate("lbl_mass"))
        self.smiles_title_label.config(text=translate("lbl_smiles"))
        self.tier_title_label.config(text=translate("lbl_tier"))

        self.checkbox_atom_num.config(text=translate("opt_atom_num"))
        self.checkbox_show_CH3.config(text=translate("show_CH3"))
        self.checkbox_show_H.config(text=translate("show_H"))
        self.checkbox_dark_mode.config(text=translate("opt_dark_mode"))

        self.terminal_notebook.tab(0, text=translate("ntb_overview_tab"))
        self.terminal_notebook.tab(1, text=translate("tab_tier1"))
        self.terminal_notebook.tab(2, text=translate("tab_tier2"))
        self.terminal_notebook.tab(3, text=translate("tab_tier3"))
        self.status_label.config(text=translate("status_ready"))

        for menu, index, key in self.menu_items:
            menu.entryconfig(index, label=translate(key))
    
    def on_lang_change(self):
        self.model.settings["language"] = self.langprefVar.get()
        self.model.save_settings()
        self.apply_language()
        
    def on_generate_click(self, event=None, add_to_history=True):
        iupac_name = self.entry.get().strip()
        if not iupac_name:
            return

        if add_to_history:
            self.model.add_to_history(iupac_name)
            self.load_history()

        result = self.model.resolve(iupac_name)

        self.formula_val_label.config(text=result.get("formula") or "N/A")
        self.mass_val_label.config(text=result.get("mass") or "N/A")
        self.smiles_val_label.config(text=result.get("smiles") or "N/A")
        self.tier_val_label.config(text=result.get("tier") or "N/A")

        self.update_terminal_tabs(result)

        image = result.get("image")
        if image is not None:
            self.current_pillow_image = image
            self.current_filepath = None
            self.display_molecule_image(image)
        else:
            self.current_pillow_image = None
            self.tk_molecule_image = None
            self.draw_space.delete("all")

        self.status_label.config(text=f"{iupac_name} - {result.get('tier') or 'N/A'}")
        
    def on_clear_click(self):
        self.entry.delete(0, tk.END)
        self.draw_space.delete("all")
        self.current_pillow_image = None
        self.tk_molecule_image = None
        self.current_filepath = None
        self.formula_val_label.config(text="N/A")
        self.mass_val_label.config(text="N/A")
        self.smiles_val_label.config(text="N/A")
        self.tier_val_label.config(text="N/A")
        self.update_terminal_tabs({})
        self.status_label.config(text=self.model.translations("status_ready"))
        
    def on_history_select(self, event):
        selection = self.history_listbox.curselection()
        if not selection:
            return
        query = self.history_listbox.get(selection[0])
        self.entry.delete(0, tk.END)
        self.entry.insert(0, query)
        self.on_generate_click(add_to_history=False)
        
    def on_clear_history(self):
        self.model.clear_history()
        self.load_history()
        
    def on_search_mode_change(self):
        mode = self.searchpreferenceVar.get()
        self.model.settings["search_mode"] = mode
        self.model.save_settings()
        self.status_label.config(text=f"{self.model.translations('menu_search_pref')}: {self.model.translations(f'mode_{mode}')}")
        
    def on_render_option_change(self):
        self.model.settings["show_atom_numbers"] = self.atom_numVar.get()
        self.model.settings["show_CH3"] = self.CH3_var.get()
        self.model.settings["show_H"] = self.H_var.get()
        self.model.save_settings()
        if self.entry.get().strip():
            self.on_generate_click()
            
    def _write_image(self, filepath: str):
        img = self.current_pillow_image
        if filepath.lower().endswith((".jpg", ".jpeg")) and img.mode == "RGBA":
            img = img.convert("RGB")
        img.save(filepath)
        self.current_filepath = filepath
        self.status_label.config(text=f"Saved: {filepath}")

    def on_save(self):
        if self.current_pillow_image is None:
            self.on_save_image()
            return
        if self.current_filepath:
            self._write_image(self.current_filepath)
        else:
            self.on_save_image()

    def on_save_image(self):
        translate = self.model.translations
        if self.current_pillow_image is None:
            messagebox.showinfo("Molle-Draw", translate("no_image_mesagebox_info"))
            return
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg")],
        )
        if filepath:
            self._write_image(filepath)
            
    def write_terminal_tab(self, text_widget: tk.Text, content: str):
        text_widget.config(state="normal")
        text_widget.delete("1.0", tk.END)
        if content:
            text_widget.insert("1.0", content)
        text_widget.config(state="disabled")

    def update_terminal_tabs(self, result: dict):
        self.write_terminal_tab(self.overview_text, result.get("overview_log", ""))
        self.write_terminal_tab(self.tierone_text, result.get("tier1_log", ""))
        self.write_terminal_tab(self.pyopsin_text, result.get("tier2_log", ""))
        self.write_terminal_tab(self.pubchempy_text, result.get("tier3_log", ""))

    def display_molecule_image(self, pil_image: PIL.Image.Image | None):
        self.draw_space.delete("all")
        if pil_image is None:
            return

        cw = self.draw_space.winfo_width()
        ch = self.draw_space.winfo_height()
        img = pil_image.copy()
        if cw > 20 and ch > 20:
            img.thumbnail((cw - 16, ch - 16), PIL.Image.Resampling.LANCZOS)

        self.tk_molecule_image = PIL.ImageTk.PhotoImage(img)
        self.draw_space.create_image(
            max(cw, img.width) // 2,
            max(ch, img.height) // 2,
            image=self.tk_molecule_image,
            anchor="center",
        )

    def _on_canvas_resize(self, _event):
        if self.current_pillow_image is not None:
            self.display_molecule_image(self.current_pillow_image)

    def load_history(self):
        self.history_listbox.delete(0, tk.END)
        for item in self.model.history:
            self.history_listbox.insert(tk.END, item)
            
    def add_to_history(self, query: str):
        if query in self.model.history:
            idx = self.model.history.index(query)
            self.model.history.pop(idx)
            self.history_listbox.delete(idx)
        self.model.history.insert(0, query)
        self.history_listbox.insert(0, query)
            
    def on_close(self):
        self.model.save_settings()
        self.destroy()

    def tempfunc(self):
        """
           temporary test function to test the UI buttons.
           finished project should not print this!
        """
        print("Temporary function to test functionality! change the command!!!")
        
    
        
##################################################
# temporary for testing the UI in place 
if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()