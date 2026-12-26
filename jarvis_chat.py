"""
╔══════════════════════════════════════════════════════╗
║       J.A.R.V.I.S - Interface de Chat por Texto     ║
╚══════════════════════════════════════════════════════╝

Dependências (muito simples - sem microfone!):
    pip install requests wikipedia-api psutil

tkinter já vem instalado com o Python, não precisa instalar!
"""

import tkinter as tk
from tkinter import scrolledtext, font
import datetime
import webbrowser
import random
import platform
import subprocess
import os
import threading

# ── Importações opcionais ────────────────────────────
try:
    import requests
    REQUESTS_OK = True
except ImportError:
    REQUESTS_OK = False

try:
    import psutil
    PSUTIL_OK = True
except ImportError:
    PSUTIL_OK = False

try:
    import wikipediaapi
    WIKI_OK = True
except ImportError:
    WIKI_OK = False


# ═══════════════════════════════════════════════
#              CONFIGURAÇÕES
# ═══════════════════════════════════════════════

CONFIG = {
    "nome_assistente": "Jarvis",
    "nome_usuario": "Mestre",
    "cidade_clima": "Recife",
}

CORES = {
    "fundo":         "#0a0a0f",
    "fundo_chat":    "#0d0d14",
    "fundo_input":   "#12121c",
    "borda":         "#1e1e2e",
    "azul_neon":     "#00d4ff",
    "azul_escuro":   "#003d5c",
    "branco":        "#e8eaf6",
    "cinza":         "#5c6080",
    "jarvis_balao":  "#0d1b2a",
    "user_balao":    "#0a1628",
    "verde":         "#00ff88",
    "amarelo":       "#ffd700",
    "vermelho":      "#ff4757",
}


# ═══════════════════════════════════════════════
#              CÉREBRO DO JARVIS
# ═══════════════════════════════════════════════

class CerebroJarvis:

    DIAS = ["segunda-feira", "terça-feira", "quarta-feira",
            "quinta-feira", "sexta-feira", "sábado", "domingo"]
    MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
              "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]

    PIADAS = [
        "Por que o programador foi ao médico? Porque estava com Java fria! 😄",
        "O que o zero disse pro oito? Belo cinto! 😂",
        "Por que os programadores preferem o modo escuro? Porque a luz atrai bugs! 🐛",
        "Quantos programadores precisam para trocar uma lâmpada? Nenhum, é problema de hardware! 💡",
        "Por que o Python cruzou a estrada? Para chegar ao outro lado do objeto! 🐍",
        "Sabe o que é um programador sem café? Um bug humano! ☕",
    ]

    SAUDACOES = [
        f"Olá, {CONFIG['nome_usuario']}! Como posso ajudar?",
        f"Oi! Pronto para o que precisar, {CONFIG['nome_usuario']}.",
        f"Ei! Me diga o que precisa.",
    ]

    AJUDA_TEXTO = """
📋 COMANDOS QUE SEI FAZER:

⏰  hora / que horas são
📅  data / que dia é hoje
🌤️  clima / temperatura em [cidade]
🔍  pesquisar [termo] / o que é [termo]
😄  piada / me faça rir
💻  sistema / cpu / ram / memória
🌐  abrir google / youtube / github
🧮  calculadora
⏱️  timer [N] segundos/minutos
👤  quem é você / seu nome
❓  ajuda / comandos

Pode escrever naturalmente, não precisa de comando exato!
"""

    def __init__(self):
        pass

    def responder(self, texto: str) -> str:
        c = texto.lower().strip()

        # Encerrar
        if any(p in c for p in ["sair", "fechar", "tchau", "até logo", "desligar"]):
            return "__SAIR__"

        # Ajuda
        if any(p in c for p in ["ajuda", "comandos", "o que você faz", "o que pode fazer", "help"]):
            return self.AJUDA_TEXTO

        # Cumprimentos
        if any(p in c for p in ["olá", "oi", "bom dia", "boa tarde", "boa noite", "ei", "hey"]):
            return random.choice(self.SAUDACOES)

        # Hora
        if any(p in c for p in ["que horas", "hora atual", "horas são", "hora"]):
            agora = datetime.datetime.now()
            return f"⏰ São {agora.strftime('%H:%M')} ({agora.strftime('%H horas e %M minutos')})."

        # Data
        if any(p in c for p in ["que dia", "data", "dia é hoje", "que data", "dia da semana"]):
            agora = datetime.datetime.now()
            dia = self.DIAS[agora.weekday()]
            mes = self.MESES[agora.month - 1]
            return f"📅 Hoje é {dia}, {agora.day} de {mes} de {agora.year}."

        # Clima
        if any(p in c for p in ["clima", "temperatura", "tempo hoje", "vai chover", "previsão"]):
            cidade = CONFIG["cidade_clima"]
            for prep in [" em ", " de ", " do ", " da ", " para "]:
                if prep in c:
                    cidade = c.split(prep)[-1].strip().title()
                    break
            return self._clima(cidade)

        # Wikipedia / Pesquisa
        if any(p in c for p in ["pesquisar", "pesquise", "o que é", "quem foi", "quem é", "me fale sobre", "wikipedia", "o que são"]):
            termos_remover = [
                "pesquisar sobre", "pesquisar", "pesquise sobre", "pesquise",
                "o que é", "quem foi", "quem é", "me fale sobre",
                "no wikipedia", "wikipedia sobre", "o que são",
            ]
            termo = c
            for t in sorted(termos_remover, key=len, reverse=True):
                termo = termo.replace(t, "").strip()
            if termo:
                return self._wikipedia(termo)
            return "🔍 Sobre o que você quer pesquisar?"

        # Piada
        if any(p in c for p in ["piada", "me faça rir", "conta uma piada", "me divirta"]):
            return f"😄 {random.choice(self.PIADAS)}"

        # Sistema
        if any(p in c for p in ["sistema operacional", "info do pc", "informações do sistema"]):
            so = platform.system()
            versao = platform.release()
            maquina = platform.machine()
            return f"💻 Sistema: {so} {versao} ({maquina})"

        if any(p in c for p in ["cpu", "processador", "ram", "memória", "memória ram", "desempenho"]):
            return self._cpu_ram()

        # Navegador
        if "youtube" in c:
            threading.Thread(target=lambda: webbrowser.open("https://www.youtube.com"), daemon=True).start()
            return "▶️ Abrindo YouTube no navegador!"

        if "github" in c:
            threading.Thread(target=lambda: webbrowser.open("https://www.github.com"), daemon=True).start()
            return "🐙 Abrindo GitHub no navegador!"

        if any(p in c for p in ["google", "navegador", "internet", "abrir site"]):
            threading.Thread(target=lambda: webbrowser.open("https://www.google.com"), daemon=True).start()
            return "🌐 Abrindo Google no navegador!"

        # Calculadora
        if any(p in c for p in ["calculadora", "calcular", "cálculo"]):
            threading.Thread(target=self._calculadora, daemon=True).start()
            return "🧮 Abrindo calculadora!"

        # Timer
        if any(p in c for p in ["timer", "temporizador", "cronômetro", "alarme"]):
            return self._iniciar_timer(c)

        # Nome / identidade
        if any(p in c for p in ["qual seu nome", "quem é você", "como você se chama", "seu nome", "quem você é"]):
            return (
                f"🤖 Sou {CONFIG['nome_assistente']}, seu assistente virtual pessoal!\n"
                "Fui criado para te ajudar com informações, tarefas e muito mais.\n"
                "Digite 'ajuda' para ver tudo que posso fazer."
            )

        # Projeto / programação
        if any(p in c for p in ["projeto", "código", "programar", "programação", "python"]):
            return (
                "👨‍💻 Vamos programar! Posso te ajudar com:\n"
                "• Dúvidas sobre Python\n"
                "• Ideias para projetos\n"
                "• Pesquisar documentação\n"
                "O que você está construindo?"
            )

        # Não reconhecido
        sugestoes = [
            f"Hmm, não entendi '{texto}'. Tente digitar 'ajuda' para ver os comandos! 🤔",
            f"Não reconheci esse comando. Digite 'ajuda' para ver o que posso fazer! 💡",
            f"Ainda estou aprendendo! Digite 'ajuda' para ver meus comandos disponíveis. 🎓",
        ]
        return random.choice(sugestoes)

    # ── Helpers ────────────────────────────────
    def _clima(self, cidade: str) -> str:
        if not REQUESTS_OK:
            return "⚠️ Instale o requests: pip install requests"
        try:
            url = f"https://wttr.in/{cidade}?format=%t+%C&lang=pt"
            resp = requests.get(url, timeout=5)
            if resp.status_code == 200:
                return f"🌤️ Clima em {cidade}: {resp.text.strip()}"
            return "❌ Não consegui obter o clima agora."
        except Exception:
            return "❌ Erro ao acessar informações do clima."

    def _wikipedia(self, termo: str) -> str:
        if not WIKI_OK:
            return "⚠️ Instale: pip install wikipedia-api"
        try:
            wiki = wikipediaapi.Wikipedia(user_agent="Jarvis/1.0", language="pt")
            page = wiki.page(termo)
            if page.exists():
                resumo = page.summary[:500]
                return f"📖 **{page.title}**\n\n{resumo}...\n\n🔗 {page.fullurl}"
            return f"❌ Não encontrei '{termo}' no Wikipedia."
        except Exception:
            return "❌ Erro ao pesquisar no Wikipedia."

    def _cpu_ram(self) -> str:
        if not PSUTIL_OK:
            return "⚠️ Instale: pip install psutil"
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory()
        disco = psutil.disk_usage("/")
        barra_cpu = self._barra(cpu)
        barra_ram = self._barra(ram.percent)
        return (
            f"💻 **Desempenho do Sistema**\n\n"
            f"CPU:  {barra_cpu} {cpu:.1f}%\n"
            f"RAM:  {barra_ram} {ram.percent:.1f}%\n"
            f"      ({round(ram.used/(1024**3),1)}GB / {round(ram.total/(1024**3),1)}GB)\n"
            f"Disco: {round(disco.free/(1024**3),1)}GB livres de {round(disco.total/(1024**3),1)}GB"
        )

    def _barra(self, pct: float, tamanho: int = 10) -> str:
        cheio = int(pct / 100 * tamanho)
        return "█" * cheio + "░" * (tamanho - cheio)

    def _calculadora(self):
        so = platform.system()
        try:
            if so == "Windows":
                os.startfile("calc.exe")
            elif so == "Linux":
                for app in ["gnome-calculator", "kcalc", "xcalc"]:
                    if subprocess.run(["which", app], capture_output=True).returncode == 0:
                        subprocess.Popen([app])
                        break
            elif so == "Darwin":
                subprocess.Popen(["open", "-a", "Calculator"])
        except Exception:
            pass

    def _iniciar_timer(self, c: str) -> str:
        segundos = 60
        tokens = c.split()
        for i, tok in enumerate(tokens):
            if tok.isdigit():
                n = int(tok)
                if i + 1 < len(tokens) and "minuto" in tokens[i + 1]:
                    segundos = n * 60
                else:
                    segundos = n
                break

        def _contar():
            import time
            time.sleep(segundos)
            # Notificação no terminal (a UI vai mostrar a mensagem)
            print(f"\a⏰ TIMER DE {segundos}s FINALIZADO!")

        threading.Thread(target=_contar, daemon=True).start()
        mins = segundos // 60
        secs = segundos % 60
        if mins > 0:
            return f"⏱️ Timer de {mins}min {secs}s iniciado! Avisarei quando terminar."
        return f"⏱️ Timer de {segundos} segundos iniciado!"


# ═══════════════════════════════════════════════
#            INTERFACE GRÁFICA (TKINTER)
# ═══════════════════════════════════════════════

class JarvisGUI:
    def __init__(self):
        self.cerebro = CerebroJarvis()
        self.root = tk.Tk()
        self._configurar_janela()
        self._construir_ui()
        self._mensagem_boas_vindas()

    def _configurar_janela(self):
        self.root.title("J.A.R.V.I.S — Assistente Virtual")
        self.root.geometry("780x620")
        self.root.minsize(600, 480)
        self.root.configure(bg=CORES["fundo"])
        # Centraliza na tela
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f"+{x}+{y}")
        self.root.protocol("WM_DELETE_WINDOW", self._fechar)

    def _construir_ui(self):
        # ── Cabeçalho ────────────────────────────
        header = tk.Frame(self.root, bg=CORES["fundo"], pady=0)
        header.pack(fill="x", padx=0, pady=0)

        # Linha decorativa topo
        tk.Frame(self.root, bg=CORES["azul_neon"], height=2).pack(fill="x")

        topo = tk.Frame(self.root, bg=CORES["fundo_chat"], pady=12)
        topo.pack(fill="x", padx=0)

        tk.Label(
            topo,
            text="⬡  J.A.R.V.I.S",
            font=("Consolas", 18, "bold"),
            fg=CORES["azul_neon"],
            bg=CORES["fundo_chat"],
        ).pack(side="left", padx=20)

        tk.Label(
            topo,
            text="Just A Rather Very Intelligent System",
            font=("Consolas", 9),
            fg=CORES["cinza"],
            bg=CORES["fundo_chat"],
        ).pack(side="left", padx=4)

        self.status_label = tk.Label(
            topo,
            text="● ONLINE",
            font=("Consolas", 9, "bold"),
            fg=CORES["verde"],
            bg=CORES["fundo_chat"],
        )
        self.status_label.pack(side="right", padx=20)

        # Linha separadora
        tk.Frame(self.root, bg=CORES["borda"], height=1).pack(fill="x")

        # ── Área de chat ─────────────────────────
        chat_frame = tk.Frame(self.root, bg=CORES["fundo_chat"])
        chat_frame.pack(fill="both", expand=True, padx=0, pady=0)

        self.chat_area = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            state="disabled",
            font=("Consolas", 11),
            bg=CORES["fundo_chat"],
            fg=CORES["branco"],
            insertbackground=CORES["azul_neon"],
            selectbackground=CORES["azul_escuro"],
            relief="flat",
            borderwidth=0,
            padx=16,
            pady=12,
            spacing3=6,
        )
        self.chat_area.pack(fill="both", expand=True)

        # Tags de cor por tipo de mensagem
        self.chat_area.tag_config("jarvis_nome",  foreground=CORES["azul_neon"],  font=("Consolas", 10, "bold"))
        self.chat_area.tag_config("jarvis_texto", foreground=CORES["branco"],     font=("Consolas", 11))
        self.chat_area.tag_config("user_nome",    foreground=CORES["amarelo"],    font=("Consolas", 10, "bold"))
        self.chat_area.tag_config("user_texto",   foreground="#c8caf0",           font=("Consolas", 11))
        self.chat_area.tag_config("hora",         foreground=CORES["cinza"],      font=("Consolas", 9))
        self.chat_area.tag_config("separador",    foreground=CORES["borda"])

        # ── Rodapé / Input ────────────────────────
        tk.Frame(self.root, bg=CORES["borda"], height=1).pack(fill="x")

        rodape = tk.Frame(self.root, bg=CORES["fundo_input"], pady=12)
        rodape.pack(fill="x", padx=0)

        # Campo de texto
        input_frame = tk.Frame(rodape, bg=CORES["borda"], bd=1, relief="flat")
        input_frame.pack(side="left", fill="x", expand=True, padx=(16, 8))

        self.entrada = tk.Entry(
            input_frame,
            font=("Consolas", 12),
            bg=CORES["fundo_input"],
            fg=CORES["branco"],
            insertbackground=CORES["azul_neon"],
            relief="flat",
            borderwidth=8,
        )
        self.entrada.pack(fill="x", expand=True)
        self.entrada.bind("<Return>", self._enviar)
        self.entrada.bind("<FocusIn>", lambda e: self._placeholder_off())
        self.entrada.bind("<FocusOut>", lambda e: self._placeholder_on())
        self.entrada.focus()

        # Placeholder
        self._placeholder_texto = "Digite uma mensagem..."
        self._placeholder_ativo = False
        self._placeholder_on()

        # Botão enviar
        self.btn_enviar = tk.Button(
            rodape,
            text="ENVIAR  ▶",
            font=("Consolas", 10, "bold"),
            bg=CORES["azul_neon"],
            fg=CORES["fundo"],
            activebackground="#00aacc",
            activeforeground=CORES["fundo"],
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
            command=self._enviar,
        )
        self.btn_enviar.pack(side="right", padx=(0, 16))

        # Dica de atalho
        tk.Label(
            rodape,
            text="Enter para enviar  •  Digite 'ajuda' para ver os comandos",
            font=("Consolas", 8),
            fg=CORES["cinza"],
            bg=CORES["fundo_input"],
        ).pack(side="bottom", pady=(4, 0))

    # ── Placeholder ──────────────────────────────
    def _placeholder_on(self):
        if not self.entrada.get():
            self.entrada.insert(0, self._placeholder_texto)
            self.entrada.config(fg=CORES["cinza"])
            self._placeholder_ativo = True

    def _placeholder_off(self):
        if self._placeholder_ativo:
            self.entrada.delete(0, tk.END)
            self.entrada.config(fg=CORES["branco"])
            self._placeholder_ativo = False

    # ── Exibir mensagens ─────────────────────────
    def _adicionar_mensagem(self, remetente: str, texto: str, tipo: str = "jarvis"):
        self.chat_area.config(state="normal")

        hora = datetime.datetime.now().strftime("%H:%M")

        if tipo == "jarvis":
            self.chat_area.insert(tk.END, f"\n  ⬡ {remetente}", "jarvis_nome")
            self.chat_area.insert(tk.END, f"  {hora}\n", "hora")
            # Processa markdown básico (negrito com **)
            linhas = texto.split("\n")
            for linha in linhas:
                self.chat_area.insert(tk.END, f"    {linha}\n", "jarvis_texto")
        else:
            self.chat_area.insert(tk.END, f"\n  ▶ {remetente}", "user_nome")
            self.chat_area.insert(tk.END, f"  {hora}\n", "hora")
            self.chat_area.insert(tk.END, f"    {texto}\n", "user_texto")

        self.chat_area.insert(tk.END, "\n")
        self.chat_area.config(state="disabled")
        self.chat_area.see(tk.END)

    # ── Enviar mensagem ───────────────────────────
    def _enviar(self, event=None):
        if self._placeholder_ativo:
            return

        texto = self.entrada.get().strip()
        if not texto:
            return

        self.entrada.delete(0, tk.END)
        self._adicionar_mensagem(CONFIG["nome_usuario"], texto, tipo="user")

        # Processa em thread para não travar a UI
        threading.Thread(
            target=self._processar_resposta,
            args=(texto,),
            daemon=True,
        ).start()

    def _processar_resposta(self, texto: str):
        self.root.after(0, lambda: self.status_label.config(text="● PENSANDO...", fg=CORES["amarelo"]))

        resposta = self.cerebro.responder(texto)

        if resposta == "__SAIR__":
            self.root.after(0, lambda: self._adicionar_mensagem(
                CONFIG["nome_assistente"],
                f"Até logo, {CONFIG['nome_usuario']}! Encerrando sistemas... 👋",
                tipo="jarvis",
            ))
            self.root.after(1500, self._fechar)
            return

        self.root.after(0, lambda: self._adicionar_mensagem(
            CONFIG["nome_assistente"],
            resposta,
            tipo="jarvis",
        ))
        self.root.after(0, lambda: self.status_label.config(text="● ONLINE", fg=CORES["verde"]))

    # ── Boas-vindas ───────────────────────────────
    def _mensagem_boas_vindas(self):
        hora = datetime.datetime.now().hour
        if hora < 12:
            periodo = "Bom dia"
        elif hora < 18:
            periodo = "Boa tarde"
        else:
            periodo = "Boa noite"

        self._adicionar_mensagem(
            CONFIG["nome_assistente"],
            f"{periodo}, {CONFIG['nome_usuario']}! Sistemas online. ✅\n"
            f"Sou o {CONFIG['nome_assistente']}, seu assistente virtual.\n"
            "Digite 'ajuda' para ver tudo que posso fazer por você!",
            tipo="jarvis",
        )

    def _fechar(self):
        self.root.destroy()

    def iniciar(self):
        self.root.mainloop()


# ═══════════════════════════════════════════════
#                     MAIN
# ═══════════════════════════════════════════════

if __name__ == "__main__":
    app = JarvisGUI()
    app.iniciar()
