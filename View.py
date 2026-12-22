import tkinter as tk
import tkinter.ttk as ttk
import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox
import Model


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
        
        # Style and themes
        self.style = ttk.Style(self)
        self.style.theme_use("default")
        
        #item registiration
        self.menu_items = []
        self.layout_items = []
        
        #build layouts 
        #I wil build functions for each UI functionality 
        # and they will be initilized here.
        self.build_menubar()
        self.build_layout()
        print("FROM MODEL:", repr(self.model.settings["dark_mode"]), type(self.model.settings["dark_mode"]))
        print("FROM BOOLVAR:", repr(self.is_dark_mode.get()))
        self.apply_theme()
        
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
        self.file_menu.add_command(label=translate("menu_save"), command=self.tempfunc)
        self.register_menuitem(self.file_menu, "menu_save")
        
        self.file_menu.add_command(label=translate("menu_save_as"), command= self.tempfunc)
        self.register_menuitem(self.file_menu, "menu_save_as")
        
        self.file_menu.add_separator() #save, save as... / ...
        
        
        #preferences submenu
        self.submenu_preferences = tk.Menu(self.file_menu, tearoff=0)
        self.submenu_preferences.add_command(label=translate("menu_profiles"), command=self.tempfunc)
        self.register_menuitem(self.submenu_preferences, "menu_profiles")
        
        self.submenu_search = tk.Menu(self.submenu_preferences, tearoff=0)
        for val in range(8):
            self.submenu_search.add_radiobutton(label= translate(f"mode_{val}"), variable=self.searchpreferenceVar, value=val, command=self.tempfunc)
            self.register_menuitem(self.submenu_search, translate(f"mode_{val}"))
        
        self.submenu_search.add_separator() # {search preferences}... / ...
        self.submenu_search.add_command(label=translate("menu_search_settings"), command=self.tempfunc)
        self.register_menuitem(self.submenu_search, "menu_search_settings")
        
        self.submenu_preferences.add_cascade(label=translate("menu_search_pref"), menu= self.submenu_search)
        self.register_menuitem(self.submenu_preferences, "menu_search_pref")
        
        self.file_menu.add_cascade(label=translate("menu_preferences"), menu= self.submenu_preferences)
        #{search preferences}... / . search settings
        
        # for exit to be the lowest option on the file menu
        self.file_menu.add_separator()
        self.file_menu.add_command(label=translate("menu_exit"), command=self.destroy)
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
        self.entry.bind("<Return>", self.tempfunc) #enter keyboard support
        
        #Generate button (to draw the molecule)
        self.generate_button = ttk.Button(self.searchBar,command=self.tempfunc)
        self.generate_button.grid(row=0, column=1, padx=(0, 4))
        self.generate_button.config(text=translate("btn_generate"))
        self.register_layoutitem(self.generate_button, "btn_generate")
        
        #Clear button
        self.clear_button = ttk.Button(self.searchBar, command=self.tempfunc)
        self.clear_button.grid(row=0, column=2, padx=(0,4))
        self.clear_button.config(text=translate("btn_clear"))
        self.register_layoutitem(self.clear_button, "btn_clear")

        #homework mode button (will open homework window to get pdfs of names and/or skeletal drawings)
        self.homeworkmode_button = ttk.Button(self.searchBar,command=self.tempfunc)
        self.homeworkmode_button.grid(row=0, column=3, padx=(0, 4))
        self.homeworkmode_button.config(text=translate("btn_homework"))
        self.register_layoutitem(self.homeworkmode_button, "btn_homework")
        
        #TEMPORARY!!! dark mode button to test functionality
        # self.temp_dark_mode_btn = ttk.Button(self.searchBar,command=self.toggle_dark_mode)
        # self.temp_dark_mode_btn.grid(row=0, column=4, padx=(0,4))
        # self.temp_dark_mode_btn.config(text="Temp Dark mode")
        
        ### HISTORY BOX ###
        
        self.history_frame = ttk.Frame(self,padding=6)
        self.history_frame.grid(row=1, column=0, sticky="ns", padx=(8,4))
        self.history_frame.rowconfigure(0,weight=1)
        
        self.history_listbox = tk.Listbox(self.history_frame, width=24, activestyle="dotbox")
        self.history_listbox.grid(row=0,column=0, sticky="ns")
        
        #scrollbar
        self.history_scroll = ttk.Scrollbar(self.history_frame, orient="vertical", command=self.history_listbox.yview)
        self.history_scroll.grid(row=0, column=1, sticky="ns")
        self.history_listbox.config(yscrollcommand=self.history_scroll.set)
        
        #clear history button
        self.clear_history_button = ttk.Button(self.history_frame,command=self.tempfunc)
        self.clear_history_button.grid(row=1,column=0, columnspan=2, sticky="ew", pady=(6,0))
        self.clear_history_button.config(text=translate("btn_clear_history"))
        
        ### DRAWING SPACE ###
        self.draw_space = tk.Canvas(self, bg="white", highlightthickness=1, highlightbackground="#cccccc")
        self.draw_space.grid(row=1, column=1, sticky="nswe", padx=4, pady=4)
        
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
        
        #SMILES:
        self.smiles_str_label = ttk.Label(self.property_frame, font=("TkDefaultFont", 9, "bold"))
        self.smiles_str_label.grid(row=4, column=0, sticky="w")
        self.smiles_str_label.config(text=translate("lbl_smiles"))
        
        self.smiles_str_label = ttk.Label(self.property_frame, text="N/A")
        self.smiles_str_label.grid(row=5,column=0, sticky="w")
        
        #resolved tier:
        self.tier_label = ttk.Label(self.property_frame, font=("TkDefaultFont", 9, "bold"))
        self.tier_label.grid(row=6, column=0, sticky="w")
        self.tier_label.config(text=translate("lbl_tier"))
        
        self.tier_label = ttk.Label(self.property_frame, text="N/A")
        self.tier_label.grid(row=7,column=0, sticky="w")
        
        
        ttk.Separator(self.property_frame,orient="horizontal").grid(row=8, column=0,sticky="ew", pady=6)
        
        #check box buttons (quick settings)
        
        #show atom numbers
        self.checkbox_atom_num = ttk.Checkbutton(self.property_frame,variable=self.atom_numVar, command=self.tempfunc)
        self.checkbox_atom_num.grid(row=9,column=0,sticky="w",pady=2)
        self.checkbox_atom_num.config(text=translate("opt_atom_num"))
        
        #show terminal CH3
        self.checkbox_show_CH3 = ttk.Checkbutton(self.property_frame,variable=self.CH3_var, command=self.tempfunc)
        self.checkbox_show_CH3.grid(row=10,column=0,sticky="w",pady=2)
        self.checkbox_show_CH3.config(text=translate("show_CH3"))
        
        #show explicit H
        self.checkbox_show_H = ttk.Checkbutton(self.property_frame,variable=self.H_var, command=self.tempfunc)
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
        self.apply_theme()
        
    def apply_language(self):
        translate = self.model.translations
        
        self.generate_button.config(text=translate("btn_generate"))
        self.clear_button.config(text=translate("btn_clear"))
        self.homeworkmode_button.config(text=translate("btn_homework"))
        self.history_frame.config(text=translate("history_title"))
        self.clear_history_button.config(text=translate("btn_clear_history"))

        self.property_frame.config(text=translate("props_title"))
        self.formula_title_label.config(text=translate("lbl_formula"))
        self.mass_label.config(text=translate("lbl_mass"))
        self.smiles_str_label.config(text=translate("lbl_smiles"))
        self.tier_label.config(text=translate("lbl_tier"))

        self.checkbox_atom_num.config(text=translate("opt_atom_num"))
        self.checkbox_show_CH3.config(text=translate("opt_terminal_ch3"))
        self.checkbox_show_H.config(text=translate("opt_explicit_h"))
        self.checkbox_dark_mode.config(text=translate("opt_dark_mode"))

        self.terminal_notebook.tab(0, text=translate("tab_staircase"))
        self.tierone_tab.tab(1, text=translate("tab_tier1"))
        self.pyopsin_tab.tab(2, text=translate("tab_tier2"))
        self.pubchempy_tab.tab(3, text=translate("tab_tier3"))
        self.status_label.config(text=translate("status_ready"))
        
        for menu, index, key in self.menu_items:
            menu.entryconfig(index, label=translate(key))
    
    def on_lang_change(self):
        self.model.settings["language"] = self.langprefVar.get()
        self.model.save_settings()
        self.apply_language()
    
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