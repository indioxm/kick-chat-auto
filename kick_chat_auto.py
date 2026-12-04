import random
import threading
import time
import customtkinter as ctk
from tkinter import messagebox

try:
    import pyautogui
except ImportError:
    pyautogui = None


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")


class KickChatBot:
    BG = "#101418"
    CARD = "#1A2229"
    CARD_ALT = "#202B33"
    TEXT = "#F2F5F7"
    MUTED = "#9AA8B2"
    GREEN = "#22C55E"
    GREEN_HOVER = "#16A34A"
    RED = "#EF4444"

    def __init__(self, root):
        self.root = root
        self.root.title("Kick Chat Auto")
        self.root.geometry("620x760")
        self.root.minsize(580, 700)
        self.root.configure(fg_color=self.BG)

        self.running = False
        self.worker = None
        self.chat_position = None
        self.next_send_at = None
        self.cycle_started_at = None
        self.interval_seconds = 600
        self.messages_snapshot = []

        self.build_ui()
        self.refresh_countdown()
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def build_ui(self):
        header = ctk.CTkFrame(self.root, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(24, 16))

        title_area = ctk.CTkFrame(header, fg_color="transparent")
        title_area.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            title_area, text="KICK CHAT AUTO",
            font=ctk.CTkFont(family="Segoe UI", size=23, weight="bold"),
            text_color=self.TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_area, text="Automatize mensagens no chat da sua live",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=self.MUTED
        ).pack(anchor="w", pady=(3, 0))

        ctk.CTkLabel(
            header, text="BETA", fg_color="#173B2A", text_color="#75E5A0",
            corner_radius=8, font=ctk.CTkFont(size=10, weight="bold"),
            padx=12, pady=6
        ).pack(side="right", anchor="center")

        position_card = self.make_card(self.root, "01  •  POSIÇÃO DO CHAT")
        position_card.pack(fill="x", padx=28, pady=8)

        self.pos_label = ctk.CTkLabel(
            position_card, text="●  Posição ainda não configurada",
            text_color="#F6C76A", font=ctk.CTkFont(size=12)
        )
        self.pos_label.pack(anchor="w", padx=18, pady=(2, 10))

        pos_row = ctk.CTkFrame(position_card, fg_color="transparent")
        pos_row.pack(fill="x", padx=18, pady=(0, 16))

        ctk.CTkButton(
            pos_row, text="Capturar posição  ·  5s",
            command=self.capture_position, height=38, width=205,
            fg_color=self.CARD_ALT, hover_color="#2B3943",
            text_color=self.TEXT, corner_radius=9
        ).pack(side="left")

        ctk.CTkLabel(
            pos_row, text="Mova o mouse para a caixa de mensagem.",
            text_color=self.MUTED, font=ctk.CTkFont(size=11)
        ).pack(side="left", padx=12)

        interval_card = self.make_card(self.root, "02  •  FREQUÊNCIA DE ENVIO")
        interval_card.pack(fill="x", padx=28, pady=8)

        interval_row = ctk.CTkFrame(interval_card, fg_color="transparent")
        interval_row.pack(fill="x", padx=18, pady=(2, 8))

        ctk.CTkLabel(
            interval_row, text="Enviar uma mensagem a cada",
            text_color=self.TEXT, font=ctk.CTkFont(size=13)
        ).pack(side="left")

        self.interval = ctk.StringVar(value="10")
        self.interval_box = ctk.CTkComboBox(
            interval_row, variable=self.interval,
            values=["10", "15", "20", "30", "45", "60", "90", "120"],
            width=105, height=36, corner_radius=8,
            border_color="#34434D", button_color="#2A3943",
            button_hover_color="#3A4B56", dropdown_fg_color=self.CARD,
            dropdown_hover_color=self.CARD_ALT, text_color=self.TEXT
        )
        self.interval_box.pack(side="left", padx=10)

        ctk.CTkLabel(
            interval_row, text="minutos",
            text_color=self.MUTED, font=ctk.CTkFont(size=12)
        ).pack(side="left")

        ctk.CTkLabel(
            interval_card,
            text="Você também pode digitar outro valor. Mínimo permitido: 10 minutos.",
            text_color=self.MUTED, font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=18, pady=(0, 15))

        messages_card = self.make_card(self.root, "03  •  MENSAGENS")
        messages_card.pack(fill="both", expand=True, padx=28, pady=8)

        ctk.CTkLabel(
            messages_card,
            text="Adicione uma mensagem por linha. O bot escolherá aleatoriamente.",
            text_color=self.MUTED, font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=18, pady=(0, 9))

        self.messages = ctk.CTkTextbox(
            messages_card, height=175, corner_radius=9,
            fg_color="#11191F", border_width=1, border_color="#2B3943",
            text_color=self.TEXT, font=ctk.CTkFont(family="Consolas", size=12),
            scrollbar_button_color="#3A4B56",
            scrollbar_button_hover_color="#52636E"
        )
        self.messages.pack(fill="both", expand=True, padx=18, pady=(0, 16))
        self.messages.insert("1.0", "GG\nGGS\nEasy\nBoa!\nKKKKK\nBrabo demais\nEssa foi boa")

        controls = ctk.CTkFrame(self.root, fg_color="transparent")
        controls.pack(fill="x", padx=28, pady=(10, 4))

        self.start_button = ctk.CTkButton(
            controls, text="▶  INICIAR", command=self.start,
            height=44, corner_radius=10, fg_color=self.GREEN,
            hover_color=self.GREEN_HOVER, text_color="#07130B",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.start_button.pack(side="left", fill="x", expand=True, padx=(0, 6))

        self.pause_button = ctk.CTkButton(
            controls, text="■  PARAR", command=self.stop,
            height=44, corner_radius=10, fg_color="#303B43",
            hover_color="#43515B", text_color=self.TEXT,
            font=ctk.CTkFont(size=13, weight="bold"), state="disabled"
        )
        self.pause_button.pack(side="left", fill="x", expand=True, padx=6)

        self.test_button = ctk.CTkButton(
            controls, text="TESTAR", command=self.send_test,
            height=44, corner_radius=10, fg_color=self.CARD_ALT,
            hover_color="#2B3943", text_color=self.TEXT,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.test_button.pack(side="left", fill="x", expand=True, padx=(6, 0))

        timer_card = ctk.CTkFrame(
            self.root, fg_color=self.CARD, corner_radius=12,
            border_width=1, border_color="#26323A"
        )
        timer_card.pack(fill="x", padx=28, pady=(12, 8))

        ctk.CTkLabel(
            timer_card, text="CONTAGEM REGRESSIVA PARA A PRÓXIMA AÇÃO",
            text_color="#AAB8C1", font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=18, pady=(14, 2))

        self.countdown = ctk.CTkLabel(
            timer_card, text="00:00",
            text_color=self.GREEN,
            font=ctk.CTkFont(family="Segoe UI", size=34, weight="bold")
        )
        self.countdown.pack(anchor="center", pady=(0, 4))

        self.progress = ctk.CTkProgressBar(
            timer_card, height=8, corner_radius=8,
            progress_color=self.GREEN, fg_color="#303B43"
        )
        self.progress.pack(fill="x", padx=18, pady=(2, 8))
        self.progress.set(0)

        self.timer_hint = ctk.CTkLabel(
            timer_card, text="O cronômetro começa quando você clicar em Iniciar.",
            text_color=self.MUTED, font=ctk.CTkFont(size=10)
        )
        self.timer_hint.pack(anchor="center", pady=(0, 12))

        status_card = ctk.CTkFrame(
            self.root, fg_color=self.CARD, corner_radius=12,
            border_width=1, border_color="#26323A"
        )
        status_card.pack(fill="x", padx=28, pady=(0, 8))

        self.status = ctk.CTkLabel(
            status_card, text="●  Aguardando configuração",
            text_color=self.MUTED, font=ctk.CTkFont(size=12, weight="bold")
        )
        self.status.pack(anchor="w", padx=16, pady=12)

        ctk.CTkLabel(
            self.root, text="O bot só envia mensagens enquanto estiver ativo.",
            text_color="#71808A", font=ctk.CTkFont(size=10)
        ).pack(pady=(3, 15))

    def make_card(self, parent, heading):
        card = ctk.CTkFrame(
            parent, fg_color=self.CARD, corner_radius=12,
            border_width=1, border_color="#26323A"
        )
        ctk.CTkLabel(
            card, text=heading, text_color="#AAB8C1",
            font=ctk.CTkFont(size=11, weight="bold")
        ).pack(anchor="w", padx=18, pady=(14, 12))
        return card

    def capture_position(self):
        if pyautogui is None:
            messagebox.showerror(
                "Dependência ausente",
                "Instale o PyAutoGUI com: py -m pip install pyautogui"
            )
            return
        self.status.configure(
            text="●  Mova o mouse para a caixa do chat...",
            text_color="#F6C76A"
        )
        self.root.after(5000, self.finish_capture)

    def finish_capture(self):
        if not self.root.winfo_exists():
            return
        self.chat_position = pyautogui.position()
        self.pos_label.configure(
            text=f"●  Posição definida: X={self.chat_position.x}, Y={self.chat_position.y}",
            text_color="#75E5A0"
        )
        self.status.configure(
            text="●  Posição capturada com sucesso", text_color=self.GREEN
        )

    def get_messages(self):
        return [
            line.strip()
            for line in self.messages.get("1.0", "end").splitlines()
            if line.strip()
        ]

    def send_message(self, message):
        if self.chat_position is None:
            raise RuntimeError("Capture primeiro a posição da caixa de mensagem.")
        pyautogui.click(self.chat_position.x, self.chat_position.y)
        time.sleep(0.25)
        pyautogui.write(message, interval=0.04)
        pyautogui.press("enter")

    def send_test(self):
        if pyautogui is None:
            messagebox.showerror(
                "Dependência ausente",
                "Instale com: py -m pip install pyautogui"
            )
            return
        messages = self.get_messages()
        if not messages:
            messagebox.showwarning("Mensagens", "Adicione pelo menos uma mensagem.")
            return
        try:
            self.send_message(random.choice(messages))
            self.status.configure(
                text="●  Mensagem de teste enviada", text_color=self.GREEN
            )
        except Exception as error:
            messagebox.showerror("Não foi possível enviar", str(error))

    def start(self):
        if pyautogui is None:
            messagebox.showerror(
                "Dependência ausente",
                "No terminal, execute: py -m pip install pyautogui"
            )
            return
        if self.chat_position is None:
            messagebox.showwarning(
                "Configuração", "Capture a posição da caixa de mensagem primeiro."
            )
            return

        messages = self.get_messages()
        if not messages:
            messagebox.showwarning("Mensagens", "Adicione pelo menos uma mensagem.")
            return

        try:
            minutes = float(self.interval.get().replace(",", "."))
            if minutes < 10:
                messagebox.showwarning(
                    "Intervalo", "Use um intervalo de pelo menos 10 minutos."
                )
                return
        except ValueError:
            messagebox.showwarning(
                "Intervalo", "Digite um número válido de minutos."
            )
            return

        self.messages_snapshot = messages
        self.interval_seconds = minutes * 60
        self.running = True
        self.cycle_started_at = time.time()
        self.next_send_at = self.cycle_started_at + self.interval_seconds
        self.start_button.configure(state="disabled")
        self.pause_button.configure(state="normal")
        self.status.configure(text="●  Automação ativa", text_color=self.GREEN)
        self.worker = threading.Thread(target=self.send_loop, daemon=True)
        self.worker.start()

    def send_loop(self):
        while self.running:
            remaining = self.next_send_at - time.time()
            if remaining > 0:
                time.sleep(min(1, remaining))
                continue
            if not self.running:
                break
            try:
                self.send_message(random.choice(self.messages_snapshot))
                self.root.after(0, lambda: self.status.configure(
                    text="●  Última mensagem enviada", text_color=self.GREEN
                ))
            except Exception as error:
                self.root.after(0, lambda err=str(error): self.status.configure(
                    text=f"Erro: {err}", text_color=self.RED
                ))
                self.root.after(0, self.stop)
                break
            self.cycle_started_at = time.time()
            self.next_send_at = self.cycle_started_at + self.interval_seconds

    def stop(self):
        self.running = False
        self.start_button.configure(state="normal")
        self.pause_button.configure(state="disabled")
        self.status.configure(text="●  Automação parada", text_color=self.MUTED)
        self.countdown.configure(text="00:00")
        self.progress.set(0)
        self.timer_hint.configure(text="Cronômetro pausado.")

    def refresh_countdown(self):
        if self.running and self.next_send_at:
            now = time.time()
            remaining = max(0, int(self.next_send_at - now))
            total_seconds = max(1, self.interval_seconds)
            elapsed = max(0, now - (self.cycle_started_at or now))
            progress_value = min(1, elapsed / total_seconds)

            hours, remainder = divmod(remaining, 3600)
            minutes, seconds = divmod(remainder, 60)
            if hours:
                timer_text = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            else:
                timer_text = f"{minutes:02d}:{seconds:02d}"

            self.countdown.configure(text=timer_text)
            self.progress.set(progress_value)
            self.timer_hint.configure(
                text=f"Próxima mensagem automática em {timer_text}"
            )
        if self.root.winfo_exists():
            self.root.after(250, self.refresh_countdown)

    def close(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    app = ctk.CTk()
    bot = KickChatBot(app)
    app.mainloop()
