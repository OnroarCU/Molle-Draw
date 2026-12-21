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
        self.style.theme_use("clam")
        
        #item registiration
        self.menu_items = []
        self.layout_items = []
        
        #build layouts 
        #I wil build functions for each UI functionality 
        # and they will be initilized here.
        self.build_menubar()
        self.build_layout()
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
        self.language_menu.add_radiobutton(label="English", variable=self.langprefVar, value="EN", command=self.tempfunc)
        self.language_menu.add_radiobutton(label="Türkçe", variable=self.langprefVar, value="TR", command=self.tempfunc)
        self.language_menu.add_radiobutton(label="Čeština", variable=self.langprefVar, value="CS", command=self.tempfunc)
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
        self.temp_dark_mode_btn = ttk.Button(self.searchBar,command=self.toggle_dark_mode)
        self.temp_dark_mode_btn.grid(row=0, column=4, padx=(0,4))
        self.temp_dark_mode_btn.config(text="Temp Dark mode")
        
        ### HISTORY BOX ###
        
        self.history_frame = ttk.Frame(self,padding=6)
        self.history_frame.grid(row=1, column=0, sticky="ns", padx=(8,4))
        self.history_frame.rowconfigure(0,weight=1)
        
        self.history_listbox = tk.Listbox(self.history_frame, width=24, activestyle="dotbox")
        self.history_listbox.grid(row=0,column=0, sticky="ns")
        
        #scrollbar
        history_scroll = ttk.Scrollbar(self.history_frame, orient="vertical", command=self.history_listbox.yview)
        history_scroll.grid(row=0, column=1, sticky="ns")
        self.history_listbox.config(yscrollcommand=history_scroll.set)
        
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
        
        
        
        
    ##################################################
    # FUNCTIONALİTY
    
    def apply_theme(self):
        # if self.is_dark_mode:
        #     gray = "#1e1e1e"
        #     light_gray = "#252526"
        #     light = "#e0e0e0"
        # else:
        #     light = "#FFFFFF"
        #     dark_gray = "#111111"
        
        if self.is_dark_mode:
            color = {
            "bg": "#1e1e1e",
            "panel": "#252526",
            "fg": "#e0e0e0",
            "hover": "#383838",
            "border": "#444444",
            }
        else:
            color = {
            "bg": "#f0f0f0",
            "panel": "#ffffff",
            "fg": "#111111",
            "hover": "#e0e0e0",
            "border": "#cccccc",
            }
            
            
        #styling with stylename configuration in other words ttk items
        self.style.configure("TMenubutton", fieldbackground=color["panel"], foreground=color["fg"]) # I thought we were using ttk menubutton so I implemented this but we use tk but in case we use I will keep it here
        self.style.configure("TEntry", fieldbackground=color["panel"], foreground=color["fg"], insertcolor=color["fg"], bordercolor=color["border"])
        self.style.configure("TFrame", background=color["bg"])
        self.style.configure("TLabel", background=color["bg"], foreground=color["fg"])
        self.style.configure("TLabelframe", background=color["bg"], bordercolor=color["border"])
        self.style.configure("TLabelframe.Label", background=color["bg"], foreground=color["fg"])
        self.style.configure("TButton", background=color["panel"], foreground=color["fg"])
        self.style.configure("T")
        
        self.style.map("TButton", background=[("active", color["hover"])])
        #Non ttk items 
        self.draw_space.config(bg=color["bg"])
        # menu bar and menubar items
        for menu in (
            self.menubar,
            self.file_menu,
            self.submenu_preferences,
            self.submenu_search,
            self.settings_menu,
            self.language_menu,
            # I dont like how the menu bar is the same color as the window and not a little lighter or darker I will change it eventually.
        ):
            menu.config(
                bg=color["panel"],
                fg=color["fg"],
                activebackground=color["hover"],
                activeforeground=color["fg"],
                selectcolor=color["fg"],
                bd=0,
                activeborderwidth=0,
            )
            
        self.config(bg=color["bg"])
        
    def toggle_dark_mode(self):
        self.is_dark_mode = not self.is_dark_mode
        self.apply_theme()
        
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