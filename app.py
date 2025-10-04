# app.py

import threading
import tkinter as tk
import os, json

from tkinter import ttk, messagebox
from constants   import EVENTS, TRIGGER_IDS
from connectors  import get_categories, get_actions
from listener    import run_tiktok_listener
from auditor     import audit_event
from profile_1 import new_profile, save_profile, load_profile

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TikTok ↔ Bakoshi Multi-Event")
        self.geometry("1360x768")
        self.resizable(True, True)

        # Menu de Perfil
        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="Novo Perfil",    command=lambda: new_profile(self))
        file_menu.add_command(label="Carregar Perfil", command=lambda: load_profile(self))
        file_menu.add_command(label="Salvar Perfil",   command=lambda: save_profile(self))
        menubar.add_cascade(label="Arquivo", menu=file_menu)
        self.config(menu=menubar)

        # Username
        frm_user = ttk.Frame(self)
        frm_user.pack(fill="x", padx=10, pady=(10,0))
        ttk.Label(frm_user, text="TikTok Username (@):").pack(side="left")
        self.ent_user = ttk.Entry(frm_user, width=25)
        self.ent_user.insert(0, "@insolitogames")
        self.ent_user.pack(side="left", padx=(5,0))

        # Container de mapeamentos
        self.frame_rows = ttk.Frame(self)
        self.frame_rows.pack(padx=10, pady=10, fill="x")

        # Controle
        ctrl = ttk.Frame(self)
        ctrl.pack(fill="x", padx=10)
        ttk.Button(ctrl, text="➕ Adicionar Mapeamento", command=self.add_row).pack(side="left")
        self.btn_start = ttk.Button(ctrl, text="▶️ Start Listening", command=self.on_toggle_listening)
        self.btn_start.pack(side="left", padx=5)
        self.btn_pause = ttk.Button(ctrl, text="❚❚ Pause", command=self.toggle_pause, state="disabled")
        self.btn_pause.pack(side="left", padx=5)

        # Carrega categorias
        try:
            cats = get_categories()
            self.categories = {c["categoryName"]: c["categoryId"] for c in cats}
            self.cat_names  = list(self.categories.keys())
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao carregar categorias:\n{e}")
            self.cat_names = []
            self.btn_start.config(state="disabled")

        # Carrega Gifts
        path_gifts = os.path.join(os.path.dirname(__file__), "data", "gifts.tiktok.json")
        with open(path_gifts, encoding="utf-8") as f:
            data = json.load(f)
        gifts = data.get("GiftList", data)
        gifts.sort(key=lambda g: g["diamond_count"])
        self.gift_list = gifts
        self.gift_names = ["Qualquer Gift"] + [
            f"{g['name']} ({g['diamond_count']})" for g in self.gift_list
        ]

        self.rows      = []
        self.paused    = False
        self.listening = False
        self.listener_thread = None

        self.add_row()

    def toggle_pause(self):
        self.paused = not self.paused
        self.btn_pause.config(text="▶️ Resume" if self.paused else "❚❚ Pause")

    def on_toggle_listening(self):
        if not self.listening:
            self.start_listening()
        else:
            self.stop_listening()

    def start_listening(self):
        username = self.ent_user.get().strip()
        if not username.startswith("@"):
            messagebox.showwarning("Atenção", "Username precisa começar com '@'.")
            return

        # preenche mappings só com linhas habilitadas
        mappings = []
        for r in self.rows:
            if not r["var_enabled"].get():
                continue

            evt_name = r["evt_cb"].get()
            ev_cls    = EVENTS[evt_name]
            cat_id    = self.categories[r["cat_cb"].get()]
            act_id    = r["actions_dict"][r["act_cb"].get()]
            thr_get   = lambda r=r: int(r["thr_sb"].get())
            en_get    = lambda r=r: r["var_enabled"].get()

            # gift específico?
            if evt_name == "Gift" and r["gift_cb"].get() != self.gift_names[0]:
                # usa o Name para mapear
                gift_name = r["gift_cb"].get()
                gift_obj  = next(g for g in self.gift_list if g["name"] == gift_name)
                gift_filter = gift_name          # vamos filtrar pelo nome
                trigger_id  = 4                  # código para specific gift
            else:
                gift_filter = None
                trigger_id  = TRIGGER_IDS[ev_cls]

            mappings.append((
                ev_cls,
                cat_id,
                act_id,
                thr_get,
                en_get,
                trigger_id,
                gift_filter
            ))

        if not mappings:
            messagebox.showwarning("Atenção", "Adicione ao menos um mapeamento habilitado.")
            return

        # bloqueia UI
        self.ent_user.config(state="disabled")
        for r in self.rows:
            r["evt_cb"].config(state="disabled")
            r["cat_cb"].config(state="disabled")
            r["act_cb"].config(state="disabled")
            r["thr_sb"].config(state="disabled")
            r["gift_cb"].config(state="disabled")  # desabilita o combo de gifts
        self.btn_start.config(text="⏹️ Stop Listening")
        self.btn_pause.config(state="normal")
        self.listening = True

        # inicia listener em thread
        def _target():
            run_tiktok_listener(
                mappings,
                username,
                paused_getter=lambda: self.paused,
                stop_getter=lambda: not self.listening
            )
        self.listener_thread = threading.Thread(target=_target, daemon=True)
        self.listener_thread.start()

        messagebox.showinfo("OK", f"Escutando @{username} com {len(mappings)} mapeamentos.")

    def stop_listening(self):
        self.listening = False
        # reabilita UI
        self.ent_user.config(state="normal")
        for r in self.rows:
            r["evt_cb"].config(state="readonly")
            r["cat_cb"].config(state="readonly")
            r["act_cb"].config(state="readonly")
            r["thr_sb"].config(state="normal")
        self.btn_start.config(text="▶️ Start Listening")
        self.btn_pause.config(state="disabled")
        messagebox.showinfo("Stopped", "Listener parado. Edite livremente.")

    def add_row(self):
        row = {}
        frm = ttk.Frame(self.frame_rows)
        frm.pack(fill="x", pady=3)

        row["var_enabled"] = tk.BooleanVar(value=True)
        ttk.Checkbutton(frm, variable=row["var_enabled"]).pack(side="left", padx=5)

        row["evt_cb"] = ttk.Combobox(
            frm,
            values=list(EVENTS.keys()),
            state="readonly",
            width=12
        )
        row["evt_cb"].current(0)
        row["evt_cb"].pack(side="left", padx=5)

        row["gift_cb"] = ttk.Combobox(
            frm,
            values=self.gift_names,
            state="readonly",
            width=30
        )
        row["gift_cb"].current(0)

        row["thr_sb"] = tk.Spinbox(frm, from_=1, to=9999, width=5)
        row["thr_sb"].delete(0, "end")
        row["thr_sb"].insert(0, "1")
        row["thr_sb"].pack(side="left", padx=5)

        row["cat_cb"] = ttk.Combobox(
            frm,
            values=self.cat_names,
            state="readonly",
            width=25
        )
        row["cat_cb"].current(0)
        row["cat_cb"].bind("<<ComboboxSelected>>", lambda e, r=row: self.on_cat_selected(r))
        row["cat_cb"].pack(side="left", padx=5)

        initial_cat = self.categories[row["cat_cb"].get()]
        acts = get_actions(initial_cat)
        row["actions_dict"] = {a["actionName"]: a["actionId"] for a in acts}
        row["act_cb"] = ttk.Combobox(
            frm,
            values=list(row["actions_dict"].keys()),
            state="readonly",
            width=40
        )
        if acts:
            row["act_cb"].current(0)
        row["act_cb"].pack(side="left", padx=5)

        row["evt_cb"].bind("<<ComboboxSelected>>", lambda e, r=row: self.on_event_selected(r))
        self.on_event_selected(row)

        ttk.Button(
            frm,
            text="❌",
            width=3,
            command=lambda r=row: self.remove_row(r)
        ).pack(side="left", padx=5)

        row["frame"] = frm
        self.rows.append(row)


    def remove_row(self, row):
        row["frame"].destroy()
        self.rows.remove(row)

    def on_cat_selected(self, row):
        """
        Atualiza lista de ações quando muda a categoria.
        """
        cat_id = self.categories[row["cat_cb"].get()]
        acts = get_actions(cat_id)
        row["actions_dict"] = {a["actionName"]: a["actionId"] for a in acts}
        row["act_cb"]["values"] = list(row["actions_dict"].keys())
        if acts:
            row["act_cb"].current(0)

    def on_event_selected(self, row):
        """Mostra o combo de gift só quando o evento for Gift."""
        if row["evt_cb"].get() == "Gift":
            row["gift_cb"].pack(side="left", padx=5, before=row["thr_sb"])
        else:
            # oculta e reseta pra “Qualquer Gift”
            row["gift_cb"].pack_forget()
            row["gift_cb"].set(self.gift_names[0])


if __name__ == "__main__":
    app = App()
    app.mainloop()
