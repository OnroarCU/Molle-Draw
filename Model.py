import json
import os
import pyopsin
import pubchempy as pcp
from rdkit import Chem
from rdkit.Chem import Descriptors, Draw, rdMolDescriptors


DEFAULT_SETTINGS = {
    "language": "EN",
    "search_mode": 0,
    "dark_mode": False,
    "show_atom_numbers": False,
    "show_CH3": False,
    "show_H": False,
}

SEARCH_MODE_ROUTES = {
    0: [1, 2, 3],  # Hybrid
    1: [1, 2],     # Offline Only
    2: [2, 3],     # PyOPSIN and PubChemPy
    3: [3],        # Online Only
    4: [1],        # Tier 1 Only
    5: [2],        # PyOPSIN Only
    6: [3],        # PubChemPy Only
    7: [1, 2, 3],  # Custom (placeholder)
}

TRANSLATIONS = {
    "EN": {
        "menu_file": "File",
        "menu_save": "Save Image...",
        "menu_save_as": "Save As...",
        "menu_preferences": "Preferences",
        "menu_profiles": "Profiles",
        "menu_search_pref": "Search Preferences",
        "menu_search_settings": "Search Selection Settings",
        "menu_exit": "Exit",
        "menu_settings": "Settings",
        "menu_open_settings": "Open Settings",
        "menu_language": "Language",
        "mode_0": "Hybrid (Recommended)",
        "mode_1": "Offline Only",
        "mode_2": "PyOPSIN and PubChemPy",
        "mode_3": "Online Only",
        "mode_4": "Tier 1 Only (Offline)",
        "mode_5": "PyOPSIN Only (Offline)",
        "mode_6": "PubChemPy Only (Online)",
        "mode_7": "Custom",
        "btn_generate": "Generate",
        "btn_clear": "Clear",
        "btn_homework": "Homework PDF",
        "history_title": "History",
        "btn_clear_history": "Clear History",
        "props_title": "Molecule Info & Display",
        "lbl_formula": "Formula:",
        "lbl_mass": "Molar Mass:",
        "lbl_smiles": "SMILES:",
        "lbl_tier": "Resolved Tier:",
        "opt_atom_num": "Show Atom Numbers",
        "show_CH3": "Show Terminal CH3",
        "show_H": "Show Explicit H",
        "opt_dark_mode": "Dark Mode",
        "tab_staircase": "Search Staircase Trace",
        "hw_title": "Homework & Answer Key Generator",
        "hw_instructions": "Enter one IUPAC molecule name per line:",
        "hw_mix_label": "Question Format:",
        "hw_mix_names": "Names Only (Draw Structure)",
        "hw_mix_structs": "Structures Only (Write Name)",
        "hw_mix_random": "Random Mix (Both Directions)",
        "hw_shuffle": "Shuffle Question Order",
        "hw_btn_create": "Generate Worksheet & Answer Key PDFs",
        "settings_title": "Application Settings",
        "settings_save": "Save & Apply",
        "ntb_overview_tab": "Overview",
        "tab_tier1": "Tier 1 Token Breakdown",
        "tab_tier2": "PyOPSIN Token Breakdown",
        "tab_tier3": "PubChemPy Token Breakdown",
        "status_ready": "Ready... Enter an IUPAC molecule name above.",
        "no_image_mesagebox_info": "Molle-Draw, No molecule image to save yet."

    },
    "CS": {
        "menu_file": "Soubor",
        "menu_save": "Uložit obrázek...",
        "menu_save_as": "Uložit jako...",
        "menu_preferences": "Předvolby",
        "menu_profiles": "Profily",
        "menu_search_pref": "Předvolby vyhledávání",
        "menu_search_settings": "Nastavení výběru vyhledávání",
        "menu_exit": "Ukončit",
        "menu_settings": "Nastavení",
        "menu_open_settings": "Otevřít nastavení",
        "menu_language": "Jazyk",
        "mode_0": "Hybridní (Doporučeno)",
        "mode_1": "Pouze offline",
        "mode_2": "PyOPSIN a PubChemPy",
        "mode_3": "Pouze online",
        "mode_4": "Pouze 1. vrstva (Offline)",
        "mode_5": "Pouze PyOPSIN (Offline)",
        "mode_6": "Pouze PubChemPy (Online)",
        "mode_7": "Vlastní",
        "btn_generate": "Vykreslit",
        "btn_clear": "Vymazat",
        "btn_homework": "Pracovní list PDF",
        "history_title": "Historie",
        "btn_clear_history": "Smazat historii",
        "props_title": "Informace a zobrazení",
        "lbl_formula": "Vzorec:",
        "lbl_mass": "Molární hmotnost:",
        "lbl_smiles": "SMILES:",
        "lbl_tier": "Vyřešeno v:",
        "opt_atom_num": "Číslování atomů",
        "show_CH3": "Koncové skupiny CH3",
        "show_H": "Všechny vodíky (H)",
        "opt_dark_mode": "Tmavý režim",
        "tab_staircase": "Průběh vyhledávání",        
        "hw_title": "Generátor pracovního listu a klíče",
        "hw_instructions": "Zadejte jeden název IUPAC na řádek:",
        "hw_mix_label": "Formát otázek:",
        "hw_mix_names": "Pouze názvy (Nakreslit strukturu)",
        "hw_mix_structs": "Pouze struktury (Napsat název)",
        "hw_mix_random": "Náhodný mix (Oba směry)",
        "hw_shuffle": "Zamíchat pořadí otázek",
        "hw_btn_create": "Vygenerovat pracovní list a klíč PDF",
        "settings_title": "Nastavení aplikace",
        "settings_save": "Uložit a použít",
        "ntb_overview_tab": "Přehled",
        "tab_tier1": "Rozbor tokenů (1. vrstva)",
        "tab_tier2": "Rozbor tokenů (PyOPSIN)",
        "tab_tier3": "Rozbor tokenů (PubChemPy)",
        "status_ready": "Připraveno... Zadejte název IUPAC výše.",
        "no_image_mesagebox_info": "Molle-Draw, No molecule image to save yet."

    },
    "TR": {
        "menu_file": "Dosya",
        "menu_save": "Resmi Kaydet...",
        "menu_save_as": "Farklı Kaydet...",
        "menu_preferences": "Tercihler",
        "menu_profiles": "Profiller",
        "menu_search_pref": "Arama Tercihleri",
        "menu_search_settings": "Arama Seçimi Ayarları",
        "menu_exit": "Çıkış",
        "menu_settings": "Ayarlar",
        "menu_open_settings": "Ayarları Aç",
        "menu_language": "Dil",
        "mode_0": "Hibrit (Önerilen)",
        "mode_1": "Sadece Çevrimdışı",
        "mode_2": "PyOPSIN ve PubChemPy",
        "mode_3": "Sadece Çevrimiçi",
        "mode_4": "Sadece Katman 1 (Çevrimdışı)",
        "mode_5": "Sadece PyOPSIN (Çevrimdışı)",
        "mode_6": "Sadece PubChemPy (Çevrimiçi)",
        "mode_7": "Özel",
        "btn_generate": "Çiz",
        "btn_clear": "Temizle",
        "btn_homework": "Ödev PDF",
        "history_title": "Geçmiş",
        "btn_clear_history": "Geçmişi Temizle",
        "props_title": "Molekül Bilgisi ve Görünüm",
        "lbl_formula": "Formül:",
        "lbl_mass": "Mol Kütlesi:",
        "lbl_smiles": "SMILES:",
        "lbl_tier": "Çözen Katman:",
        "opt_atom_num": "Atom Numaralarını Göster",
        "show_CH3": "Uç CH3 Gruplarını Göster",
        "show_H": "Tüm Hidrojenleri (H) Göster",
        "opt_dark_mode": "Karanlık Mod",
        "tab_staircase": "Arama Basamakları",
        "hw_title": "Ödev ve Cevap Anahtarı Oluşturucu",
        "hw_instructions": "Her satıra bir IUPAC molekül adı yazın:",
        "hw_mix_label": "Soru Formatı:",
        "hw_mix_names": "Sadece İsimler (Yapıyı Çiz)",
        "hw_mix_structs": "Sadece Yapılar (İsmini Yaz)",
        "hw_mix_random": "Rastgele Karışık (İki Yönlü)",
        "hw_shuffle": "Soru Sırasını Karıştır",
        "hw_btn_create": "Ödev ve Cevap Anahtarı PDF Oluştur",
        "settings_title": "Uygulama Ayarları",
        "settings_save": "Kaydet ve Uygula",
        "ntb_overview_tab": "Genel Bakış",
        "tab_tier1": "Katman 1 Token Analizi",
        "tab_tier2": "PyOPSIN Token Analizi",
        "tab_tier3": "PubChemPy Token Analizi",
        "status_ready": "Hazır... Yukarıya bir IUPAC molekül adı girin.",
        "no_image_mesagebox_info": "Molle-Draw, No molecule image to save yet."

    },
}

class MolEngine:
    def __init__(self, settings_path="settings.json"):
        self.settings_path = settings_path
        self.settings = self.load_settings()
        self.history = []
        self._opsin = None
        
    ##################################################
    # SETTINGS, TRANSLATIONS & HISTORY

    def load_settings(self):
        """
        gets previously selected settings, 
        if none was selected or no .json file is present at the directory 
        creates a .json file and loads deafault settings
        """
        data = DEFAULT_SETTINGS.copy()
        if os.path.exists(self.settings_path):
            with open(self.settings_path, "r", encoding="utf-8") as f:
                data.update(json.load(f))
        else:
            self.save_settings(data)
        return data

    def save_settings(self, new_data=None):
        if new_data is not None:
            self.settings = new_data
        with open(self.settings_path, "w", encoding="utf-8") as f:
            json.dump(self.settings, f, indent=4, ensure_ascii=False)

    def translations(self, key: str) -> str:
        lang = self.settings.get("language", "EN")
        lang_dict = TRANSLATIONS.get(lang, TRANSLATIONS["EN"])
        return lang_dict.get(key, key)

    def add_to_history(self, query: str):
        query = (query or "").strip()
        if not query:
            return
        if query in self.history:
            self.history.remove(query)
        self.history.insert(0, query)

    def clear_history(self):
        self.history.clear()

    ##################################################
    # TIERS: IUPAC -> (smiles | None, log)

    def tier1(self, query: str) -> tuple[str | None, str]:
        return None, f"Input: {query}\nTier 1 custom parser not implemented yet."

    def run_pyopsin(self, query: str) -> tuple[str | None, str]:
        try:
            if self._opsin is None:
                self._opsin = pyopsin.PyOpsin(
                    exit_on_error=False,
                    capture_message=False,
                )
            out = self._opsin.to_smiles_single(query)
            if isinstance(out, str) and out.strip():
                smiles = out.strip()
                return smiles, f"Input: {query}\nResolved SMILES: {smiles}"
            return None, f"Input: {query}\nPyOPSIN returned no SMILES."
        except Exception as exc:
            return None, f"Input: {query}\nPyOPSIN error: {exc}"

    def run_pubchempy(self, query: str):
        try:
            compounds = pcp.get_compounds(query, "name")
        except Exception as exc:
            return None, f"Input: {query}\nPubChemPy error: {exc}"

        if not compounds:
            return None, f"Input: {query}\nNo matching compound found on PubChem."

        compound = compounds[0]
        smiles = (
            getattr(compound, "smiles", None)
            or getattr(compound, "isomeric_smiles", None)
            or getattr(compound, "canonical_smiles", None)
        )
        if not smiles:
            return None, f"Input: {query}\nFound CID {compound.cid}, but no SMILES returned."

        log = (
            f"Input: {query}\n"
            f"CID: {compound.cid}\n"
            f"PubChem IUPAC: {compound.iupac_name or 'N/A'}\n"
            f"Resolved SMILES: {smiles}"
        )
        return smiles, log
    
    ##################################################
    # RDKIT: SMILES -> INFO & IMAGE

    def enrich(self, smiles: str) -> dict:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return {"formula": "N/A", "mass": "N/A"}

        return {
            "formula": rdMolDescriptors.CalcMolFormula(mol),
            "mass": f"{Descriptors.MolWt(mol):.2f} g/mol",
        }

    def imagifymolecule(self, smiles: str):
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None

        if self.settings.get("show_H"):
            mol = Chem.AddHs(mol)
        if self.settings.get("show_atom_numbers"):
            for atom in mol.GetAtoms():
                atom.SetAtomMapNum(atom.GetIdx() + 1)

        opts = Draw.MolDrawOptions()
        opts.explicitMethyl = bool(self.settings.get("show_CH3"))
        return Draw.MolToImage(mol, size=(500, 400), options=opts)

    ##################################################
    # COMBINATOR

    def resolve(self, iupac_name: str) -> dict:
        query = (iupac_name or "").strip()
        mode = self.settings.get("search_mode", 0)
        route = SEARCH_MODE_ROUTES.get(mode, [1, 2, 3])

        tiers = {
            1: ("Tier 1 (Custom)", self.tier1),
            2: ("Tier 2 (PyOPSIN)", self.run_pyopsin),
            3: ("Tier 3 (PubChemPy)", self.run_pubchempy),
        }

        logs = {1: "Skipped.", 2: "Skipped.", 3: "Skipped."}
        overview = [f"Query: {query}", f"Route: {route}"]
        smiles = None
        tier_name = "Not Found"

        for tier_num in route:
            label, func = tiers[tier_num]
            found_smiles, log = func(query)
            logs[tier_num] = log

            if found_smiles:
                smiles = found_smiles
                tier_name = label
                overview.append(f"[{label}] SUCCESS -> {smiles}")
                break
            overview.append(f"[{label}] MISS")

        info = {"formula": "N/A", "mass": "N/A"}
        image = None
        if smiles:
            info = self.enrich(smiles)
            image = self.imagifymolecule(smiles)
            if image is None:
                overview.append("[RDKit] Failed to parse SMILES.")

        return {
            "formula": info["formula"],
            "mass": info["mass"],
            "smiles": smiles or "N/A",
            "tier": tier_name,
            "image": image,
            "overview_log": "\n".join(overview),
            "tier1_log": logs[1],
            "tier2_log": logs[2],
            "tier3_log": logs[3],
        }


if __name__ == "__main__":
    engine = MolEngine()
    res = engine.resolve("ethanol")
    print(res["overview_log"])
    print("Formula:", res["formula"], "| Mass:", res["mass"], "| Image:", res["image"] is not None)