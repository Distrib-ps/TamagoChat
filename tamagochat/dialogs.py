"""Fenêtres annexes : état, renommer, phrases, garde-robe, fréquence des phrases, message."""
import random
import tkinter as tk
from tkinter import messagebox, ttk

from . import accessories, desktop, sprites as sp
from .christmas import GIFTS, clean_odds
from . import theme as th
from .render import draw_runs, pixel_runs
from .config import ICON_FILE, STATS, STAT_COLORS, STAT_LABELS
from .phrases import PHRASE_CATEGORIES


class DialogsMixin:
    def open_stats(self):
        if self.stats_win and self.stats_win.winfo_exists():
            self.stats_win.lift()
            return
        w = self.stats_win = tk.Toplevel(self.root)
        w.title(f"{self.data['name']} : état")
        w.resizable(False, False)
        w.attributes("-topmost", True)
        w.configure(bg="#fff8ef")
        try:
            w.iconbitmap(ICON_FILE)
        except Exception:
            pass
        d = self.dpi
        width, height = int(300 * d), int(205 * d)
        c = tk.Canvas(w, width=width, height=height, bg="#fff8ef", highlightthickness=0)
        c.pack(padx=int(10 * d), pady=int(10 * d))
        x, y = self.root.winfo_pointerxy()
        w.geometry(f"+{max(0, x - width // 2)}+{max(0, y - height - int(60 * d))}")

        def refresh():
            if not w.winfo_exists():
                return
            c.delete("all")
            c.create_text(0, 0, anchor="nw", text=self.data["name"],
                          font=desktop.font(14, "bold"), fill="#3b2a22")
            for i, k in enumerate(STATS):
                top = int((38 + i * 34) * d)
                v = self.stats[k]
                c.create_text(0, top, anchor="nw", text=STAT_LABELS[k],
                              font=desktop.font(10), fill="#3b2a22")
                bx, bw, bh = int(100 * d), int(160 * d), int(16 * d)
                c.create_rectangle(bx, top + 2, bx + bw, top + 2 + bh,
                                   fill="#eee2d4", outline="#3b2a22", width=2)
                if v > 0.5:
                    c.create_rectangle(bx + 2, top + 4, bx + 2 + (bw - 4) * v / 100,
                                       top + bh, fill=STAT_COLORS[k], outline="")
                c.create_text(bx + bw + int(6 * d), top, anchor="nw", text=f"{v:.0f}",
                              font=desktop.font(10), fill="#3b2a22")
            avg = sum(self.stats.values()) / 4
            mood = ("Aux anges" if avg > 85 else "Content" if avg > 65 else "Ça va"
                    if avg > 45 else "Grognon" if avg > 25 else "Malheureux")
            if self.state == "sleep":
                mood += " (il dort)"
            c.create_text(0, int(178 * d), anchor="nw", text=f"Humeur : {mood}",
                          font=desktop.font(10, "italic"), fill="#3b2a22")
            w.after(500, refresh)

        refresh()

    def open_wardrobe(self):
        """Garde-robe : aperçu du chat habillé et, pour chaque emplacement, l'accessoire choisi
        (flèches pour en changer). Chaque changement s'applique tout de suite."""
        if self.wardrobe_win and self.wardrobe_win.winfo_exists():
            self.wardrobe_win.lift()
            return
        w = self.wardrobe_win = tk.Toplevel(self.root)
        w.title(f"La garde-robe de {self.data['name']}")
        w.resizable(False, False)
        w.attributes("-topmost", True)
        w.configure(bg=th.PAPER)
        try:
            w.iconbitmap(ICON_FILE)
        except Exception:
            pass
        s = max(3, round(5 * self.dpi))
        hat_room = max(accessories.headroom("front", {"hat": h}) for h in accessories.SLOTS["hat"][1])
        c = tk.Canvas(w, width=31 * s, height=(24 + hat_room) * s, bg=th.PAPER, highlightthickness=0)
        c.grid(row=0, column=0, columnspan=4, padx=20, pady=(16, 8))
        names = {}
        font = desktop.font(10)
        button = dict(bg=th.PAPER, fg=th.INK, activebackground=th.HOVER, activeforeground=th.INK,
                      relief="solid", bd=1, font=desktop.font(10, "bold"), cursor="hand2")

        def outfit():
            return accessories.clean(self.data.get("accessories"))

        def redraw():
            c.delete("all")
            o = outfit()
            rows = accessories.dress(sp.make_sit("happy", "normal", "up"), "front", o)
            draw_runs(c, pixel_runs(rows), s, 0, (24 + hat_room - len(rows)) * s)
            for slot, (_, items) in accessories.SLOTS.items():
                names[slot].set(items.get(o.get(slot), "Aucun"))

        def wear(new, react=True):
            self.data["accessories"] = accessories.clean(new)
            self.save()
            self.push_state()                 # la page admin voit tout de suite la tenue
            redraw()
            if react and self.state not in ("sleep", "hidden"):
                self.say("dressed", chance=0.35)

        def cycle(slot, step):
            choices = [None] + list(accessories.SLOTS[slot][1])
            o = outfit()
            o[slot] = choices[(choices.index(o.get(slot)) + step) % len(choices)]
            wear({k: v for k, v in o.items() if v})

        def surprise():
            wear({slot: random.choice(list(items)) for slot, (_, items) in accessories.SLOTS.items()
                  if random.random() < 0.7})

        for i, (slot, (label, _)) in enumerate(accessories.SLOTS.items(), start=1):
            names[slot] = tk.StringVar()
            tk.Label(w, text=label, font=font, bg=th.PAPER, fg=th.INK, anchor="w").grid(
                row=i, column=0, sticky="w", padx=(20, 10), pady=3)
            tk.Button(w, text="<", width=2, command=lambda sl=slot: cycle(sl, -1), **button).grid(
                row=i, column=1, pady=3)
            tk.Label(w, textvariable=names[slot], font=font, bg=th.PAPER, fg=th.INK, width=18).grid(
                row=i, column=2, padx=6)
            tk.Button(w, text=">", width=2, command=lambda sl=slot: cycle(sl, 1), **button).grid(
                row=i, column=3, padx=(0, 20), pady=3)
        row = len(accessories.SLOTS) + 1
        actions = tk.Frame(w, bg=th.PAPER)
        actions.grid(row=row, column=0, columnspan=4, pady=(12, 16))
        tk.Button(actions, text="Au hasard", command=surprise, padx=10, **button).pack(side="left", padx=4)
        tk.Button(actions, text="Tout enlever", command=lambda: wear({}, react=False), padx=10,
                  **button).pack(side="left", padx=4)
        w.bind("<Escape>", lambda _: w.destroy())
        redraw()
        x, y = self.root.winfo_pointerxy()
        w.geometry(f"+{max(0, x - 180)}+{max(0, y - 420)}")
        w.after(50, w.focus_force)

    def open_gift_odds(self):
        """Contenu des cadeaux de Noël : une réglette par cadeau et la chance qui en découle
        (« sur 100 cadeaux »). Chaque changement s'applique tout de suite."""
        if self.odds_win and self.odds_win.winfo_exists():
            self.odds_win.lift()
            return
        w = self.odds_win = tk.Toplevel(self.root)
        w.title("Les cadeaux du père Noël")
        w.resizable(False, False)
        w.attributes("-topmost", True)
        w.configure(bg=th.PAPER)
        try:
            w.iconbitmap(ICON_FILE)
        except Exception:
            pass
        d = self.dpi
        font, small = desktop.font(10), desktop.font(9)
        label = dict(bg=th.PAPER, fg=th.INK, font=font)
        button = dict(bg=th.PAPER, fg=th.INK, activebackground=th.HOVER, activeforeground=th.INK,
                      relief="solid", bd=1, font=desktop.font(10, "bold"), cursor="hand2")
        tk.Label(w, text=f"Ce que le père Noël met dans les cadeaux de {self.data['name']} :",
                 anchor="w", **label).grid(row=0, column=0, columnspan=3, sticky="w",
                                           padx=20, pady=(16, 8))
        values = {k: tk.IntVar(value=v) for k, v in clean_odds(self.data.get("gift_odds")).items()}
        shares = {k: tk.StringVar() for k in GIFTS}
        note = tk.StringVar()

        def refresh():
            odds = {k: v.get() for k, v in values.items()}
            total = sum(odds.values())
            used = odds if total else {k: v for k, (_, v) in GIFTS.items()}   # tout à 0 : défaut
            for k, v in used.items():
                shares[k].set(f"{round(100 * v / sum(used.values()))} %")
            note.set("Tout est à 0 : les cadeaux reprennent les chances par défaut." if not total
                     else "Mets 0 pour ne plus jamais avoir ce cadeau.")

        push = [None]

        def changed(_=None):
            self.data["gift_odds"] = {k: v.get() for k, v in values.items()}
            self.save()
            refresh()
            if push[0]:                       # la page admin est prévenue une fois la réglette lâchée
                w.after_cancel(push[0])
            push[0] = w.after(700, self.push_state)

        def reload():
            for k, v in clean_odds(self.data.get("gift_odds")).items():
                values[k].set(v)
            refresh()

        self.odds_reload = reload

        def reset():
            for k, (_, default) in GIFTS.items():
                values[k].set(default)
            changed()

        for i, (key, (name, _)) in enumerate(GIFTS.items(), start=1):
            tk.Label(w, text=name, anchor="w", **label).grid(row=i, column=0, sticky="w",
                                                            padx=(20, 10))
            tk.Scale(w, from_=0, to=100, resolution=5, orient="horizontal", showvalue=False,
                     variable=values[key], command=changed, length=int(170 * d),
                     bg=th.PAPER, fg=th.INK, troughcolor=th.HOVER, activebackground=th.ACCENT,
                     highlightthickness=0, bd=1, sliderrelief="solid", cursor="hand2").grid(
                row=i, column=1, pady=4)
            tk.Label(w, textvariable=shares[key], width=5, anchor="e", **label).grid(
                row=i, column=2, padx=(6, 20))
        row = len(GIFTS) + 1
        tk.Label(w, textvariable=note, bg=th.PAPER, fg=th.MUTED, font=small, anchor="w").grid(
            row=row, column=0, columnspan=3, sticky="w", padx=20, pady=(6, 0))
        actions = tk.Frame(w, bg=th.PAPER)
        actions.grid(row=row + 1, column=0, columnspan=3, pady=(10, 16))
        tk.Button(actions, text="Par défaut", command=reset, padx=10, **button).pack(side="left", padx=4)
        tk.Button(actions, text="Ouvrir un cadeau", command=self.start_gift, padx=10,
                  **button).pack(side="left", padx=4)
        tk.Button(actions, text="Fermer", command=w.destroy, padx=10, **button).pack(side="left", padx=4)
        w.bind("<Escape>", lambda _: w.destroy())
        refresh()
        x, y = self.root.winfo_pointerxy()
        w.geometry(f"+{max(0, x - 200)}+{max(0, y - 380)}")
        w.after(50, w.focus_force)

    def open_rename(self):
        w = tk.Toplevel(self.root)
        w.title("Renommer")
        w.resizable(False, False)
        w.attributes("-topmost", True)
        try:
            w.iconbitmap(ICON_FILE)
        except Exception:
            pass
        tk.Label(w, text="Nouveau nom :", font=desktop.font(10)).pack(padx=12, pady=(12, 4))
        v = tk.StringVar(value=self.data["name"])
        ent = tk.Entry(w, textvariable=v, font=desktop.font(11), width=22)
        ent.pack(padx=12)
        ent.select_range(0, "end")

        def ok(_=None):
            name = v.get().strip()[:24]
            if name:
                self.data["name"] = name
                self.save()
                self.say("renamed")
            w.destroy()

        tk.Button(w, text="OK", width=10, command=ok).pack(pady=10)
        ent.bind("<Return>", ok)
        ent.bind("<Escape>", lambda _: w.destroy())
        x, y = self.root.winfo_pointerxy()
        w.geometry(f"+{max(0, x - 100)}+{max(0, y - 150)}")
        w.after(50, lambda: (w.focus_force(), ent.focus_set()))

    def open_phrases(self):
        if self.phrases_win and self.phrases_win.winfo_exists():
            self.phrases_win.lift()
            return
        w = self.phrases_win = tk.Toplevel(self.root)
        w.title(f"Les phrases de {self.data['name']}")
        w.attributes("-topmost", True)
        w.minsize(480, 380)
        try:
            w.iconbitmap(ICON_FILE)
        except Exception:
            pass
        ui_font = desktop.font(10)
        frm = ttk.Frame(w, padding=12)
        frm.pack(fill="both", expand=True)
        frm.columnconfigure(1, weight=1)
        frm.rowconfigure(1, weight=1)

        labels = [label for _, label in PHRASE_CATEGORIES]
        key_of = {label: key for key, label in PHRASE_CATEGORIES}
        v_cat = tk.StringVar(value=labels[0])
        ttk.Label(frm, text="Situation :", font=ui_font).grid(row=0, column=0, sticky="w")
        combo = ttk.Combobox(frm, values=labels, textvariable=v_cat, state="readonly",
                             font=ui_font, height=20)
        combo.grid(row=0, column=1, columnspan=4, sticky="we", pady=(0, 8), padx=(6, 0))

        lb = tk.Listbox(frm, font=ui_font, activestyle="none", exportselection=False, height=12)
        sb = ttk.Scrollbar(frm, orient="vertical", command=lb.yview)
        lb.config(yscrollcommand=sb.set)
        lb.grid(row=1, column=0, columnspan=4, sticky="nsew")
        sb.grid(row=1, column=4, sticky="ns")

        v_text = tk.StringVar()
        ent = ttk.Entry(frm, textvariable=v_text, font=ui_font)
        ent.grid(row=2, column=0, columnspan=5, sticky="we", pady=8)

        status = ttk.Label(frm, font=desktop.font(9), foreground="#6b5a4e")

        def key():
            return key_of[v_cat.get()]

        def current():
            return list(self.phrases(key()))

        def store(lst, select=None):
            self.data["phrases"][key()] = lst
            self.phrases_rev += 1
            self.save()
            refresh(select)

        def refresh(select=None):
            lst = current()
            lb.delete(0, "end")
            for p in lst:
                lb.insert("end", p)
            if select is not None and lst:
                select = max(0, min(select, len(lst) - 1))
                lb.selection_set(select)
                lb.see(select)
            perso = key() in self.data["phrases"]
            n = len(lst)
            txt = f"{n} phrase{'s' if n > 1 else ''}"
            txt += " (personnalisées)" if perso else " (celles d'origine)"
            if n == 0:
                txt += " : il ne dira rien dans cette situation"
            status.config(text=txt)

        def selected():
            sel = lb.curselection()
            return sel[0] if sel else None

        def on_select(_=None):
            i = selected()
            if i is not None:
                v_text.set(lb.get(i))

        def add(_=None):
            text = v_text.get().strip()[:200]
            if not text:
                return
            lst = current() + [text]
            store(lst, len(lst) - 1)
            v_text.set("")
            ent.focus_set()

        def modify():
            i, text = selected(), v_text.get().strip()[:200]
            if i is None or not text:
                return
            lst = current()
            lst[i] = text
            store(lst, i)

        def delete():
            i = selected()
            if i is None:
                return
            lst = current()
            del lst[i]
            store(lst, i)
            v_text.set("")

        def test():
            i = selected()
            text = v_text.get().strip() or (lb.get(i) if i is not None else "")
            if text:
                if self.state == "sleep":
                    self.set_state("idle")
                self.say_text(text)

        def reset():
            if key() not in self.data["phrases"]:
                return
            if messagebox.askyesno("Rétablir", "Remettre les phrases d'origine pour cette "
                                   "situation ?\nTes phrases perso de cette situation seront "
                                   "effacées.", parent=w):
                self.data["phrases"].pop(key(), None)
                self.phrases_rev += 1
                self.save()
                refresh()

        btns = ttk.Frame(frm)
        btns.grid(row=3, column=0, columnspan=5, sticky="we")
        ttk.Button(btns, text="Ajouter", command=add).pack(side="left")
        ttk.Button(btns, text="Modifier", command=modify).pack(side="left", padx=4)
        ttk.Button(btns, text="Supprimer", command=delete).pack(side="left")
        ttk.Button(btns, text="Lui faire dire", command=test).pack(side="left", padx=4)
        ttk.Button(btns, text="Rétablir l'origine", command=reset).pack(side="right")

        status.grid(row=4, column=0, columnspan=5, sticky="w", pady=(8, 0))
        ttk.Label(frm, text="Astuce : écris {name} pour qu'il dise son propre nom. "
                  "Sélectionne une phrase pour la modifier.",
                  font=desktop.font(9), foreground="#6b5a4e").grid(
            row=5, column=0, columnspan=5, sticky="w")

        combo.bind("<<ComboboxSelected>>", lambda _: (v_text.set(""), refresh()))
        lb.bind("<<ListboxSelect>>", on_select)
        for seq in desktop.DELETE_KEYS:
            lb.bind(seq, lambda _: delete())
        ent.bind("<Return>", add)

        refresh()
        x, y = self.root.winfo_pointerxy()
        w.geometry(f"+{max(0, x - 260)}+{max(0, y - 480)}")
        w.after(50, lambda: (w.focus_force(), ent.focus_set()))

    def open_chatter_custom(self):
        w = tk.Toplevel(self.root)
        w.title("Fréquence des phrases")
        w.resizable(False, False)
        w.attributes("-topmost", True)
        try:
            w.iconbitmap(ICON_FILE)
        except Exception:
            pass
        ui_font = desktop.font(10)
        frm = ttk.Frame(w, padding=14)
        frm.pack()
        ttk.Label(frm, text=f"{self.data['name']} dit une phrase spontanée environ toutes les :",
                  font=ui_font).grid(row=0, column=0, columnspan=2, sticky="w")
        cur = self.data["chatter_s"] or 180
        v = tk.StringVar(value=f"{cur / 60:g}")
        spin = ttk.Spinbox(frm, from_=0.5, to=240, increment=0.5, textvariable=v,
                           width=7, font=ui_font)
        spin.grid(row=1, column=0, sticky="w", pady=8)
        ttk.Label(frm, text="minutes", font=ui_font).grid(row=1, column=1, sticky="w", padx=6)
        ttk.Label(frm, text="Les réponses à tes actions (caresses, repas...) ne sont pas concernées.",
                  font=desktop.font(9), foreground="#6b5a4e").grid(row=2, column=0, columnspan=2,
                                                                   sticky="w")

        def ok(_=None):
            try:
                mins = float(v.get().replace(",", "."))
            except ValueError:
                return
            self.set_chatter(max(15, min(mins * 60, 24 * 3600)))
            w.destroy()

        ttk.Button(frm, text="OK", command=ok).grid(row=3, column=0, columnspan=2, pady=(10, 0))
        spin.bind("<Return>", ok)
        w.bind("<Escape>", lambda _: w.destroy())
        x, y = self.root.winfo_pointerxy()
        w.geometry(f"+{max(0, x - 200)}+{max(0, y - 200)}")
        w.after(50, lambda: (w.focus_force(), spin.focus_set(), spin.selection_range(0, "end")))

    def open_reply(self):
        if self.reply_win and self.reply_win.winfo_exists():
            self.reply_win.lift()
            return
        w = self.reply_win = tk.Toplevel(self.root)
        w.title("Envoyer un message")
        w.resizable(False, False)
        w.attributes("-topmost", True)
        try:
            w.iconbitmap(ICON_FILE)
        except Exception:
            pass
        frm = ttk.Frame(w, padding=14)
        frm.pack()
        to = f"à {self.last_sender}" if self.last_sender else "à la personne qui t'envoie des messages"
        ttk.Label(frm, text=f"Ton message sera envoyé {to} :",
                  font=desktop.font(10)).pack(anchor="w")
        txt = tk.Text(frm, width=46, height=4, font=desktop.font(10), wrap="word")
        txt.pack(pady=8)

        def send(_=None):
            text = txt.get("1.0", "end").strip()[:500]
            if text:
                self.remote.send_reply(text)
                w.destroy()
            return "break"

        ttk.Button(frm, text="Envoyer", command=send).pack(anchor="e")
        for seq in desktop.SEND_KEYS:
            txt.bind(seq, send)
        w.bind("<Escape>", lambda _: w.destroy())
        x, y = self.root.winfo_pointerxy()
        w.geometry(f"+{max(0, x - 220)}+{max(0, y - 220)}")
        w.after(50, lambda: (w.focus_force(), txt.focus_set()))
