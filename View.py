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
        
        #item registiration
        self.menu_items = []
        self.layout_items = []
        
        #build layouts 
        #I wil build functions for each UI functionality 
        # and they will be initilized here.
        self.build_menubar()
        self.build_layout()
        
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
        menubar = tk.Menu(self)
        self.config(menu=menubar)

        ### FILE MENU ###
        file_menu = tk.Menu(menubar,tearoff=0)
        file_menu.add_command(label=translate("menu_save"), command=self.tempfunc)
        self.register_menuitem(file_menu, "menu_save")
        
        file_menu.add_command(label=translate("menu_save_as"), command= self.tempfunc)
        self.register_menuitem(file_menu, "menu_save_as")
        
        file_menu.add_separator() #save, save as... / ...
        
        
        #preferences submenu
        submenu_preferences = tk.Menu(file_menu, tearoff=0)
        submenu_preferences.add_command(label=translate("menu_profiles"), command=self.tempfunc)
        self.register_menuitem(submenu_preferences, "menu_profiles")
        
        submenu_search = tk.Menu(submenu_preferences, tearoff=0)
        for val in range(8):
            submenu_search.add_radiobutton(label= translate(f"mode_{val}"), variable=self.searchpreferenceVar, value=val, command=self.tempfunc)
            self.register_menuitem(submenu_search, translate(f"mode_{val}"))
        
        submenu_search.add_separator() # {search preferences}... / ...
        submenu_search.add_command(label=translate("menu_search_settings"), command=self.tempfunc)
        self.register_menuitem(submenu_search, "menu_search_settings")
        
        submenu_preferences.add_cascade(label=translate("menu_search_pref"), menu= submenu_search)
        self.register_menuitem(submenu_preferences, "menu_search_pref")
        
        file_menu.add_cascade(label=translate("menu_preferences"), menu= submenu_preferences)
        #{search preferences}... / . search settings
        
        # for exit to be the lowest option on the file menu
        file_menu.add_separator()
        file_menu.add_command(label=translate("menu_exit"), command=self.destroy)
        self.register_menuitem(file_menu, "menu_exit")
        
        ### SETTİNGS MENU ###
        settings_menu = tk.Menu(menubar, tearoff=0)
        
        settings_menu.add_command(label=translate("menu_open_settings"), command=self.tempfunc)
        self.register_menuitem(settings_menu, "menu_open_settings")
        
        menubar.add_cascade(label=translate("menu_file"), menu=file_menu)
        self.register_menuitem(menubar, "menu_file")
        
        ### LANGUAGE MENU ###
        language_menu = tk.Menu(menubar,tearoff=0)
        language_menu.add_radiobutton(label="English", variable=self.langprefVar, value="EN", command=self.tempfunc)
        language_menu.add_radiobutton(label="Türkçe", variable=self.langprefVar, value="TR", command=self.tempfunc)
        language_menu.add_radiobutton(label="Čeština", variable=self.langprefVar, value="CS", command=self.tempfunc)
        # becasue language change will not change how languages present we do not need to use function register_menuitem
        
        #Add cascades 
        menubar.add_cascade(label=translate("menu_settings"), menu=settings_menu)
        self.register_menuitem(menubar, "menu_settings")
        
        menubar.add_cascade(label=translate("menu_language"), menu=language_menu)
        self.register_menuitem(menubar,"menu_language")
        
    ##################################################
    #WINDOW LAYOUT GRID
    
    def register_layoutitem(self, widget, key, tab=None):
        """
        not to lose items when changing the language.
        """
        self.layout_items.append((widget, key, tab))
    
    def build_layout(self):
        translate = self.model.translations

        ### SEARCH BAR ###
        searchBar = ttk.Frame(self, padding=(8,8,8,4))
        searchBar.grid(row=0, column=0, columnspan=3, sticky="we") #will stick to either side of the window
        searchBar.columnconfigure(0, weight=1)
        
        self.entry = ttk.Entry(searchBar, font=("TkDefaultFont", 11))
        self.entry.grid(row=0, column=0, sticky="we", padx=(0,6))
        self.entry.bind("<Return>", self.tempfunc) #enter keyboard support
        
        self.generate_button = ttk.Button(searchBar,command=self.tempfunc)
        self.generate_button.grid(row=0, column=1, padx=(0, 4))
        self.generate_button.config(text=translate("btn_generate"))
        self.register_layoutitem(self.generate_button, "btn_generate")
        
        self.clear_button = ttk.Button(searchBar, command=self.tempfunc)
        self.clear_button.grid(row=0, column=2, padx=(0,4))
        self.clear_button.config(text=translate("btn_clear"))
        self.register_layoutitem(self.clear_button, "btn_clear")

        self.homeworkmode_button = ttk.Button(searchBar,command=self.tempfunc)
        self.homeworkmode_button.grid(row=0, column=3, padx=(0, 4))
        self.homeworkmode_button.config(text=translate("btn_homework"))
        self.register_layoutitem(self.homeworkmode_button, "btn_homework")
        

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