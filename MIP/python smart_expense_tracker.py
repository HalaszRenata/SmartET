"""
💡 Povestea aplicației:
Ideea de a crea această aplicație a venit din dorința de a avea un control mai bun asupra cheltuielilor personale. 
Am realizat că notițele pe hârtie sau aplicațiile complicate nu mă ajutau cu adevărat. 
Mi-am dorit un instrument simplu și intuitiv care să arate clar unde se duc banii mei. 
Astfel, am creat această aplicație de urmărire a cheltuielilor, care permite adăugarea, actualizarea și ștergerea cheltuielilor, 
dar oferă și statistici vizuale prin grafice și totaluri lunare. 
Scopul meu a fost să fie ceva vizual, ușor de folosit și care să ajute la luarea deciziilor financiare mai bune.
"""

import tkinter as tk  # Importă modulul Tkinter pentru interfață grafică
from tkinter import ttk, messagebox  # ttk pentru widget-uri stilizate, messagebox pentru ferestre de dialog
import json  # Pentru salvarea și încărcarea datelor în format JSON
import os  # Pentru verificarea existenței fișierului
from datetime import datetime  # Pentru a obține data și ora curentă
import matplotlib.pyplot as plt  # Pentru crearea graficele cheltuielilor


# ---------- DEFINIREA CLASEI PRINCIPALE ----------
class UrmaritorCheltuieli(tk.Tk):
    def __init__(self):
        super().__init__()  # Inițializează fereastra principală Tkinter
        self.title("💰 Urmăritor Cheltuieli")  # Setează titlul ferestrei
        self.geometry("800x600")  # Setează dimensiunea ferestrei
        self.resizable(False, False)  # Dezactivează redimensionarea ferestrei

        self.fisier_date = "cheltuieli.json"  # Numele fișierului unde se vor salva datele
        self.cheltuieli = []  # Lista unde vor fi stocate cheltuielile
        self.incarca_date()  # Încarcă datele existente din fișier

        self.construieste_interfata()  # Construiește interfața grafică

    # ---------- CONSTRUIRE INTERFAȚĂ ----------
    def construieste_interfata(self):
        stil = ttk.Style(self)  # Creează un obiect Style pentru personalizarea widget-urilor
        stil.theme_use("clam")  # Setează tema "clam" pentru ttk
        stil.configure("TButton", padding=6, font=("Segoe UI", 10))  # Stil pentru butoane
        stil.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))  # Stil pentru antetele tabelului

        # Titlul aplicației
        tk.Label(self, text="Urmăritor Cheltuieli",
                 font=("Segoe UI", 18, "bold"), fg="#135123").pack(pady=10)

        # Crearea unui Notebook (tab-uri)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill="both", padx=20, pady=10)

        # Crearea tab-urilor
        self.tab_cheltuieli = tk.Frame(self.notebook, bg="#f5f8ff")
        self.tab_statistici = tk.Frame(self.notebook, bg="#f5f8ff")

        # Adăugarea tab-urilor în notebook
        self.notebook.add(self.tab_cheltuieli, text="📋 Cheltuieli")
        self.notebook.add(self.tab_statistici, text="📊 Statistici")

        # Construirea conținutului fiecărui tab
        self.construieste_tab_cheltuieli()
        self.construieste_tab_statistici()

    # ---------- TAB CHELTUIELI ----------
    def construieste_tab_cheltuieli(self):
        # Frame pentru formularul de adăugare cheltuieli
        frame_formular = tk.Frame(self.tab_cheltuieli, bg="#f5f8ff")
        frame_formular.pack(pady=10)

        # Etichete pentru câmpurile formularului
        tk.Label(frame_formular, text="Descriere:", bg="#f5f8ff").grid(row=0, column=0, padx=10, pady=5)
        tk.Label(frame_formular, text="Sumă (lei):", bg="#f5f8ff").grid(row=1, column=0, padx=10, pady=5)
        tk.Label(frame_formular, text="Categorie:", bg="#f5f8ff").grid(row=2, column=0, padx=10, pady=5)

        # Variabile pentru a stoca valorile introduse
        self.descriere_var = tk.StringVar()
        self.suma_var = tk.StringVar()
        self.categorie_var = tk.StringVar(value="Altele")  # Valoare implicită

        # Câmpuri de input pentru utilizator
        tk.Entry(frame_formular, textvariable=self.descriere_var, width=40).grid(row=0, column=1)
        tk.Entry(frame_formular, textvariable=self.suma_var, width=40).grid(row=1, column=1)

        # Combobox pentru alegerea categoriei
        categorii = ["Mâncare", "Transport", "Facturi", "Distracție", "Educație", "Altele"]
        ttk.Combobox(frame_formular, textvariable=self.categorie_var, values=categorii, width=37).grid(row=2, column=1)

        # Buton pentru adăugarea cheltuielii
        tk.Button(frame_formular, text="Adaugă cheltuială", bg="#135123", fg="white",
                  command=self.adauga_cheltuiala).grid(row=3, column=0, columnspan=2, pady=10)

        # Treeview pentru afișarea cheltuielilor
        self.tabel = ttk.Treeview(self.tab_cheltuieli, columns=("Descriere", "Sumă", "Categorie", "Data"), show="headings")
        for col in ("Descriere", "Sumă", "Categorie", "Data"):
            self.tabel.heading(col, text=col)  # Numele coloanelor
            self.tabel.column(col, width=150, anchor="center")  # Lățimea și alinierea
        self.tabel.pack(pady=10, fill="x", padx=20)
        self.tabel.bind("<ButtonRelease-1>", self.selecteaza_item)  # Selectarea unui rând din tabel
        self.actualizeaza_tabel()  # Populează tabelul cu datele existente

        # Frame pentru butoanele de acțiune
        frame_actiuni = tk.Frame(self.tab_cheltuieli, bg="#f5f8ff")
        frame_actiuni.pack(pady=5)
        tk.Button(frame_actiuni, text="Șterge", bg="#135123", fg="white",
                  command=self.sterge_cheltuiala).grid(row=0, column=0, padx=10)
        tk.Button(frame_actiuni, text="Actualizează", bg="#135123", fg="white",
                  command=self.actualizeaza_cheltuiala).grid(row=0, column=1, padx=10)
        tk.Button(frame_actiuni, text="Salvează date", bg="#135123", fg="white",
                  command=self.salveaza_date).grid(row=0, column=2, padx=10)

    # ---------- TAB STATISTICI ----------
    def construieste_tab_statistici(self):
        # Titlu tab statistici
        tk.Label(self.tab_statistici, text="Statistici cheltuieli", font=("Segoe UI", 14, "bold"),
                 bg="#f5f8ff", fg="#135123").pack(pady=20)

        # Buton pentru afișarea graficului
        tk.Button(self.tab_statistici, text="Afișează grafic pe categorii",
                  command=self.afiseaza_grafic, bg="#135123", fg="white").pack(pady=10)
        # Buton pentru afișarea totalului lunar
        tk.Button(self.tab_statistici, text="Afișează total lunar",
                  command=self.afiseaza_total_lunar, bg="#135123", fg="white").pack(pady=10)

        # Etichetă pentru afișarea totalului
        self.eticheta_total = tk.Label(self.tab_statistici, text="", font=("Segoe UI", 12), bg="#f5f8ff")
        self.eticheta_total.pack(pady=10)

    # ---------- FUNCȚII LOGICE ----------
    def adauga_cheltuiala(self):
        # Preia valorile din formular
        descriere = self.descriere_var.get().strip()
        suma = self.suma_var.get().strip()
        categorie = self.categorie_var.get()
        data_curenta = datetime.now().strftime("%d/%m/%Y")  # Data curentă

        # Validarea câmpurilor
        if not descriere or not suma:
            messagebox.showwarning("Eroare", "Completează toate câmpurile!")
            return
        try:
            suma = float(suma)  # Convertim suma la float
        except ValueError:
            messagebox.showwarning("Eroare", "Suma trebuie să fie un număr!")
            return

        # Adăugăm cheltuiala în listă
        self.cheltuieli.append({
            "descriere": descriere,
            "suma": suma,
            "categorie": categorie,
            "data": data_curenta
        })
        self.salveaza_date()  # Salvăm datele
        self.actualizeaza_tabel()  # Actualizăm tabelul
        # Resetăm câmpurile formularului
        self.descriere_var.set("")
        self.suma_var.set("")
        self.categorie_var.set("Altele")

    def actualizeaza_tabel(self):
        # Șterge toate rândurile existente
        for i in self.tabel.get_children():
            self.tabel.delete(i)
        # Adaugă rândurile din lista cheltuielilor
        for ch in self.cheltuieli:
            self.tabel.insert("", tk.END, values=(ch["descriere"], f"{ch['suma']:.2f}", ch["categorie"], ch["data"]))

    def selecteaza_item(self, event):
        # Selectează rândul curent din tabel și preia valorile în formular
        selectat = self.tabel.focus()
        if selectat:
            valori = self.tabel.item(selectat, "values")
            self.descriere_var.set(valori[0])
            self.suma_var.set(valori[1])
            self.categorie_var.set(valori[2])

    def actualizeaza_cheltuiala(self):
        # Actualizează cheltuiala selectată
        selectat = self.tabel.focus()
        if not selectat:
            messagebox.showwarning("Atenție", "Selectează o cheltuială pentru actualizare!")
            return

        idx = self.tabel.index(selectat)  # Obține indexul rândului selectat

        descriere = self.descriere_var.get().strip()
        suma_str = self.suma_var.get().strip()
        categorie = self.categorie_var.get().strip()

        # Validarea câmpurilor
        if not descriere or not suma_str:
            messagebox.showwarning("Eroare", "Completează toate câmpurile!")
            return
        try:
            suma = float(suma_str)
        except ValueError:
            messagebox.showwarning("Eroare", "Suma trebuie să fie un număr!")
            return

        # Înlocuiește valorile cheltuielii
        self.cheltuieli[idx]["descriere"] = descriere
        self.cheltuieli[idx]["suma"] = suma
        self.cheltuieli[idx]["categorie"] = categorie
        self.cheltuieli[idx]["data"] = datetime.now().strftime("%d/%m/%Y")

        self.salveaza_date()
        self.actualizeaza_tabel()
        messagebox.showinfo("Succes", "Cheltuiala a fost actualizată cu succes!")

    def sterge_cheltuiala(self):
        # Șterge cheltuiala selectată
        selectat = self.tabel.focus()
        if not selectat:
            messagebox.showwarning("Atenție", "Selectează o cheltuială pentru ștergere!")
            return
        idx = self.tabel.index(selectat)
        del self.cheltuieli[idx]  # Șterge elementul din listă
        self.salveaza_date()
        self.actualizeaza_tabel()

    def afiseaza_grafic(self):
        # Afișează un grafic circular cu cheltuielile pe categorii
        if not self.cheltuieli:
            messagebox.showinfo("Info", "Nu există cheltuieli pentru afișare!")
            return

        categorii = {}
        for ch in self.cheltuieli:
            categorii[ch["categorie"]] = categorii.get(ch["categorie"], 0) + ch["suma"]

        plt.figure("Distribuția cheltuielilor")
        plt.title("Cheltuieli pe categorii")
        plt.pie(categorii.values(), labels=categorii.keys(), autopct="%1.1f%%", startangle=90)
        plt.show()

    def afiseaza_total_lunar(self):
        # Afișează totalul cheltuielilor
        if not self.cheltuieli:
            messagebox.showinfo("Info", "Nu există cheltuieli pentru afișare!")
            return
        total = sum(ch["suma"] for ch in self.cheltuieli)
        self.eticheta_total.config(text=f"💰 Total cheltuieli: {total:.2f} lei")

    def salveaza_date(self):
        # Salvează lista de cheltuieli în fișier JSON
        with open(self.fisier_date, "w") as f:
            json.dump(self.cheltuieli, f, indent=4)

    def incarca_date(self):
        # Încarcă datele din fișier JSON dacă acesta există
        if os.path.exists(self.fisier_date):
            with open(self.fisier_date, "r") as f:
                self.cheltuieli = json.load(f)


# ---------- START APLICAȚIE ----------
if __name__ == "__main__":
    app = UrmaritorCheltuieli()  # Creează instanța aplicației
    app.mainloop()  # Pornește bucla principală Tkinter