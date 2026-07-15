#!/usr/bin/env python3
"""
OPS Text Editor - Editor de texto simples
Desenvolvedor: Joaquim Pedro de Morais Filho | USAcomment.com
Extensao padrao: .ops
"""

import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

APP_NAME = "OPS Text Editor"
APP_VERSION = "1.2"
DEVELOPER = "Joaquim Pedro de Morais Filho | USAcomment.com"
DEFAULT_EXT = ".ops"
FILE_TYPES = [("Arquivo OPS", "*.ops"), ("Texto", "*.txt"), ("Todos", "*.*")]

# Tema verde claro
C = {
    "bg": "#dff5df",
    "header": "#b8e6b8",
    "toolbar": "#a3d9a3",
    "btn": "#4caf50",
    "btn_hover": "#43a047",
    "text_bg": "#f4fff4",
    "text_fg": "#1b4332",
    "accent": "#2e7d32",
    "muted": "#5a8f5a",
    "select": "#81c784",
    "cursor": "#1b5e20",
}


def resource_path(name: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


class OpsTextEditor:
    def __init__(self, root: tk.Tk, open_path: str = ""):
        self.root = root
        self.root.title(f"{APP_NAME} {APP_VERSION} - {DEVELOPER}")
        self.root.geometry("920x640")
        self.root.minsize(520, 380)
        self.root.configure(bg=C["bg"])

        self.current_file = None
        self.modified = False
        self.icon_image = None
        self._set_window_icon()

        self._build_header()
        self._build_menu()
        self._build_toolbar()
        self._build_editor()
        self._build_footer()
        self._bind_events()
        self._update_title()
        if open_path and os.path.isfile(open_path):
            self._load_path(open_path)

    def _set_window_icon(self):
        icon_png = resource_path("icon.png")
        if os.path.exists(icon_png):
            try:
                self.icon_image = tk.PhotoImage(file=icon_png)
                self.root.iconphoto(True, self.icon_image)
            except Exception:
                pass

    def _build_header(self):
        header = tk.Frame(self.root, bg=C["header"], height=72)
        header.pack(fill=tk.X, side=tk.TOP)

        if self.icon_image is None:
            icon_png = resource_path("icon.png")
            if os.path.exists(icon_png):
                try:
                    self.icon_image = tk.PhotoImage(file=icon_png)
                except Exception:
                    pass

        if self.icon_image:
            tk.Label(header, image=self.icon_image, bg=C["header"]).pack(side=tk.LEFT, padx=12, pady=8)

        info = tk.Frame(header, bg=C["header"])
        info.pack(side=tk.LEFT, fill=tk.Y, pady=10)
        tk.Label(
            info, text=APP_NAME, bg=C["header"], fg=C["accent"],
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w")
        tk.Label(
            info, text=DEVELOPER, bg=C["header"], fg=C["muted"],
            font=("Segoe UI", 9),
        ).pack(anchor="w")
        tk.Label(
            info, text="Editor .ops | Abrir | Salvar", bg=C["header"], fg=C["text_fg"],
            font=("Segoe UI", 8),
        ).pack(anchor="w")

    def _build_footer(self):
        footer = tk.Frame(self.root, bg=C["toolbar"], height=28)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        tk.Label(
            footer,
            text=f"Desenvolvido por {DEVELOPER}",
            bg=C["toolbar"],
            fg=C["accent"],
            font=("Segoe UI", 8, "italic"),
        ).pack(side=tk.RIGHT, padx=10, pady=4)

    def _build_menu(self):
        menubar = tk.Menu(self.root, bg=C["bg"], fg=C["text_fg"])
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0, bg=C["text_bg"], fg=C["text_fg"])
        file_menu.add_command(label="Novo", accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label="Abrir...", accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_command(label="Salvar", accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(label="Salvar como...", accelerator="Ctrl+Shift+S", command=self.save_as)
        file_menu.add_separator()
        file_menu.add_command(label="Sair", accelerator="Alt+F4", command=self.on_close)
        menubar.add_cascade(label="Arquivo", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0, bg=C["text_bg"], fg=C["text_fg"])
        edit_menu.add_command(label="Desfazer", accelerator="Ctrl+Z", command=lambda: self.text.event_generate("<<Undo>>"))
        edit_menu.add_command(label="Refazer", accelerator="Ctrl+Y", command=lambda: self.text.event_generate("<<Redo>>"))
        edit_menu.add_separator()
        edit_menu.add_command(label="Recortar", accelerator="Ctrl+X", command=lambda: self.text.event_generate("<<Cut>>"))
        edit_menu.add_command(label="Copiar", accelerator="Ctrl+C", command=lambda: self.text.event_generate("<<Copy>>"))
        edit_menu.add_command(label="Colar", accelerator="Ctrl+V", command=lambda: self.text.event_generate("<<Paste>>"))
        edit_menu.add_separator()
        edit_menu.add_command(label="Selecionar tudo", accelerator="Ctrl+A", command=self.select_all)
        menubar.add_cascade(label="Editar", menu=edit_menu)

        help_menu = tk.Menu(menubar, tearoff=0, bg=C["text_bg"], fg=C["text_fg"])
        help_menu.add_command(label="Guia de Comandos OPS", command=self.open_guia)
        help_menu.add_command(label="Sobre", command=self.show_about)
        menubar.add_cascade(label="Ajuda", menu=help_menu)

    def _build_toolbar(self):
        bar = tk.Frame(self.root, bg=C["toolbar"], height=44)
        bar.pack(fill=tk.X, side=tk.TOP)

        btn_style = {
            "bg": C["btn"], "fg": "white", "activebackground": C["btn_hover"],
            "activeforeground": "white", "relief": tk.FLAT, "padx": 12, "pady": 5,
            "font": ("Segoe UI", 9, "bold"),
        }

        tk.Button(bar, text="Novo", command=self.new_file, **btn_style).pack(side=tk.LEFT, padx=5, pady=7)
        tk.Button(bar, text="Abrir", command=self.open_file, **btn_style).pack(side=tk.LEFT, padx=5, pady=7)
        tk.Button(bar, text="Salvar", command=self.save_file, **btn_style).pack(side=tk.LEFT, padx=5, pady=7)
        tk.Button(bar, text="Salvar como", command=self.save_as, **btn_style).pack(side=tk.LEFT, padx=5, pady=7)
        tk.Button(bar, text="Executar OPS", command=self.run_in_prompt, bg="#1b7a34", fg="white", relief=tk.FLAT, padx=10, pady=5, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=5, pady=7)
        tk.Button(bar, text="Guia OPS", command=self.open_guia, bg="#2e7d32", fg="white", relief=tk.FLAT, padx=10, pady=5, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=5, pady=7)

        self.status_label = tk.Label(
            bar, text="Pronto", bg=C["toolbar"], fg=C["accent"], font=("Segoe UI", 9),
        )
        self.status_label.pack(side=tk.RIGHT, padx=12)

    def _build_editor(self):
        frame = tk.Frame(self.root, bg=C["bg"])
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        self.text = scrolledtext.ScrolledText(
            frame,
            wrap=tk.WORD,
            undo=True,
            font=("Consolas", 12),
            bg=C["text_bg"],
            fg=C["text_fg"],
            insertbackground=C["cursor"],
            selectbackground=C["select"],
            relief=tk.FLAT,
            padx=10,
            pady=10,
            highlightthickness=2,
            highlightbackground=C["accent"],
            highlightcolor=C["btn"],
        )
        self.text.pack(fill=tk.BOTH, expand=True)

    def _bind_events(self):
        self.text.bind("<<Modified>>", self.on_text_modified)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-S>", lambda e: self.save_as())
        self.root.bind("<Control-a>", lambda e: self.select_all())

    def on_text_modified(self, _event=None):
        if self.text.edit_modified():
            self.modified = True
            self._update_title()
            self.text.edit_modified(False)

    def _update_title(self):
        name = os.path.basename(self.current_file) if self.current_file else "Sem titulo.ops"
        mod = " *" if self.modified else ""
        self.root.title(f"{name}{mod} - {APP_NAME}")

    def _set_status(self, msg: str):
        self.status_label.config(text=msg)

    def _ensure_ops_extension(self, path: str) -> str:
        _root, ext = os.path.splitext(path)
        if not ext:
            return path + DEFAULT_EXT
        return path

    def new_file(self):
        if not self.confirm_discard():
            return
        self.text.delete("1.0", tk.END)
        self.current_file = None
        self.modified = False
        self._update_title()
        self._set_status("Novo documento")

    def _load_path(self, path: str):
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            self.text.delete("1.0", tk.END)
            self.text.insert("1.0", content)
            self.current_file = path
            self.modified = False
            self._update_title()
            self._set_status(f"Aberto: {path}")
        except Exception as exc:
            messagebox.showerror("Erro", f"Nao foi possivel abrir:\n{exc}")

    def open_file(self):
        if not self.confirm_discard():
            return
        path = filedialog.askopenfilename(
            title="Abrir arquivo",
            filetypes=FILE_TYPES,
            defaultextension=DEFAULT_EXT,
        )
        if path:
            self._load_path(path)

    def _find_prompt_exe(self) -> str:
        candidates = [
            os.path.join(os.path.dirname(sys.executable if getattr(sys, "frozen", False) else __file__), "OPS_Prompt_System.exe"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Downloads", "OPS_Prompt_System.exe"),
        ]
        for c in candidates:
            if os.path.exists(c):
                return c
        return ""

    def run_in_prompt(self):
        if self.modified or not self.current_file:
            if not self.save_file():
                return
        prompt = self._find_prompt_exe()
        if not prompt:
            messagebox.showwarning(APP_NAME, "OPS_Prompt_System.exe nao encontrado.")
            return
        subprocess.Popen([prompt, self.current_file], shell=False)
        self._set_status("Enviado ao OPS Prompt System")

    def open_guia(self):
        for path in [
            resource_path("GUIA_COMANDOS_OPS.txt"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Downloads", "GUIA_COMANDOS_OPS.txt"),
            os.path.join(os.environ.get("USERPROFILE", ""), "Downloads", "ops-prompt-runner", "GUIA_COMANDOS_OPS.txt"),
        ]:
            if os.path.exists(path):
                os.startfile(path)
                return
        messagebox.showinfo("Guia", "GUIA_COMANDOS_OPS.txt nao encontrado em Downloads.")

    def save_file(self):
        if self.current_file:
            return self._write_file(self.current_file)
        return self.save_as()

    def save_as(self):
        path = filedialog.asksaveasfilename(
            title="Salvar como",
            filetypes=FILE_TYPES,
            defaultextension=DEFAULT_EXT,
            initialfile="documento.ops",
        )
        if not path:
            return False
        path = self._ensure_ops_extension(path)
        return self._write_file(path)

    def _write_file(self, path: str) -> bool:
        path = self._ensure_ops_extension(path)
        try:
            content = self.text.get("1.0", "end-1c")
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            self.current_file = path
            self.modified = False
            self._update_title()
            self._set_status(f"Salvo: {path}")
            return True
        except Exception as exc:
            messagebox.showerror("Erro", f"Nao foi possivel salvar:\n{exc}")
            return False

    def select_all(self):
        self.text.tag_add("sel", "1.0", "end")
        return "break"

    def confirm_discard(self) -> bool:
        if not self.modified:
            return True
        answer = messagebox.askyesnocancel(
            APP_NAME,
            "Deseja salvar as alteracoes antes de continuar?",
        )
        if answer is None:
            return False
        if answer:
            return self.save_file()
        return True

    def on_close(self):
        if self.confirm_discard():
            self.root.destroy()

    def show_about(self):
        messagebox.showinfo(
            "Sobre",
            f"{APP_NAME} {APP_VERSION}\n\n"
            "Editor de texto simples\n"
            "Extensao padrao: .ops\n\n"
            f"Desenvolvedor:\n{DEVELOPER}\n\n"
            "Icone: ZicutakeVEVO (Wikimedia Commons)",
        )


def main():
    open_path = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else ""
    root = tk.Tk()
    OpsTextEditor(root, open_path=open_path)
    root.mainloop()


if __name__ == "__main__":
    main()