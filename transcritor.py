from pathlib import Path
from queue import Empty, SimpleQueue
from threading import Thread
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from transcricao import transcrever


IDIOMAS = {
    "Detectar automaticamente": None,
    "Português": "pt",
    "Inglês": "en",
    "Espanhol": "es",
}
FORMATOS = {"TXT": ".txt", "JSON": ".json"}


class Transcritor:
    def __init__(self, janela):
        self.janela = janela
        self.arquivo = tk.StringVar()
        self.modelo = tk.StringVar(value="base")
        self.idioma = tk.StringVar(value="Detectar automaticamente")
        self.formato = tk.StringVar(value="TXT")
        self.status = tk.StringVar(value="Selecione um vídeo ou áudio para começar.")
        self.resultados = SimpleQueue()
        self.ocupado = False

        janela.title("Transcritor")
        janela.minsize(560, 245)
        janela.columnconfigure(0, weight=1)
        janela.protocol("WM_DELETE_WINDOW", self.fechar)

        painel = ttk.Frame(janela, padding=20)
        painel.grid(sticky="nsew")
        painel.columnconfigure(0, weight=1)
        ttk.Label(painel, text="Vídeo ou áudio").grid(row=0, column=0, sticky="w")
        caminho = ttk.Entry(painel, textvariable=self.arquivo)
        caminho.grid(row=1, column=0, sticky="ew", padx=(0, 8), pady=(4, 0))
        procurar = ttk.Button(painel, text="Selecionar…", command=self.selecionar)
        procurar.grid(row=1, column=1, pady=(4, 0), sticky="ew")

        opcoes = ttk.Frame(painel)
        opcoes.grid(row=2, column=0, columnspan=2, sticky="w", pady=16)
        ttk.Label(opcoes, text="Modelo").grid(row=0, column=0, sticky="w")
        modelo = ttk.Combobox(
            opcoes, textvariable=self.modelo, values=("tiny", "base", "small"), width=10,
            state="readonly",
        )
        modelo.grid(row=1, column=0, padx=(0, 20), pady=(4, 0))
        ttk.Label(opcoes, text="Idioma falado").grid(row=0, column=1, sticky="w")
        idioma = ttk.Combobox(
            opcoes, textvariable=self.idioma, values=tuple(IDIOMAS), width=24,
            state="readonly",
        )
        idioma.grid(row=1, column=1, padx=(0, 20), pady=(4, 0))
        ttk.Label(opcoes, text="Formato de saída").grid(row=0, column=2, sticky="w")
        formato = ttk.Combobox(
            opcoes, textvariable=self.formato, values=tuple(FORMATOS), width=10,
            state="readonly",
        )
        formato.grid(row=1, column=2, sticky="w", pady=(4, 0))

        iniciar = ttk.Button(painel, text="Transcrever…", command=self.iniciar)
        iniciar.grid(row=3, column=1, sticky="ew")
        self.progresso = ttk.Progressbar(painel, mode="indeterminate")
        self.progresso.grid(row=3, column=0, sticky="ew", padx=(0, 8))
        ttk.Label(painel, textvariable=self.status, wraplength=500).grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(10, 0)
        )
        self.controles = (caminho, procurar, modelo, idioma, formato, iniciar)

    def selecionar(self):
        caminho = filedialog.askopenfilename(
            parent=self.janela,
            title="Selecione um vídeo ou áudio",
            filetypes=[
                ("Vídeo e áudio", "*.mp4 *.mkv *.mov *.avi *.webm *.mp3 *.wav *.m4a *.flac *.ogg"),
                ("Todos os arquivos", "*.*"),
            ],
        )
        if caminho:
            self.arquivo.set(caminho)

    def iniciar(self):
        caminho = self.arquivo.get().strip().strip('"')
        origem = Path(caminho)
        if not caminho or not origem.is_file():
            messagebox.showerror(
                "Arquivo inválido", "Selecione um arquivo de vídeo ou áudio válido.", parent=self.janela
            )
            return

        formato = self.formato.get()
        extensao = FORMATOS[formato]
        caminho_saida = filedialog.asksaveasfilename(
            parent=self.janela, title="Salvar transcrição", defaultextension=extensao,
            initialdir=str(origem.parent), initialfile=f"{origem.stem}{extensao}",
            filetypes=[(formato, f"*{extensao}")], confirmoverwrite=True,
        )
        if not caminho_saida:
            return
        destino = Path(caminho_saida)
        if destino.suffix.lower() != extensao:
            messagebox.showerror(
                "Extensão inválida", f"Salve o arquivo com a extensão {extensao}.", parent=self.janela
            )
            return

        self.ocupado = True
        for controle in self.controles:
            controle.state(["disabled"])
        self.status.set("Preparando o modelo e transcrevendo. O primeiro uso pode baixar o modelo.")
        self.progresso.start(15)
        Thread(
            target=self.executar,
            args=(origem, destino, self.modelo.get(), IDIOMAS[self.idioma.get()]),
            daemon=True,
        ).start()
        self.janela.after(100, self.verificar_resultado)

    def executar(self, origem, destino, modelo, idioma):
        try:
            encontrou_fala = transcrever(origem, destino, modelo, idioma)
        except Exception as erro:
            self.resultados.put((destino, False, str(erro) or type(erro).__name__))
        else:
            self.resultados.put((destino, encontrou_fala, None))

    def verificar_resultado(self):
        try:
            destino, encontrou_fala, erro = self.resultados.get_nowait()
        except Empty:
            self.janela.after(100, self.verificar_resultado)
            return

        self.ocupado = False
        self.progresso.stop()
        for controle in self.controles:
            controle.state(["!disabled"])

        if erro:
            self.status.set("Falha na transcrição.")
            messagebox.showerror("Falha na transcrição", erro, parent=self.janela)
            return

        mensagem = (
            "Transcrição salva" if encontrou_fala
            else "Nenhuma fala detectada. Arquivo sem trechos salvo"
        )
        self.status.set(f"{mensagem} em {destino}")

    def fechar(self):
        if self.ocupado:
            messagebox.showinfo(
                "Transcrição em andamento", "Aguarde a conclusão para fechar o programa.", parent=self.janela
            )
            return
        self.janela.destroy()


if __name__ == "__main__":
    janela = tk.Tk()
    Transcritor(janela)
    janela.mainloop()
