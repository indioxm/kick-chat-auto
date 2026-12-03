import tkinter as tk
from tkinter import messagebox
import random
import threading
import time

try:
    import pyautogui
except ImportError:
    pyautogui = None


class KickChatBot:
    def __init__(self, root):
        self.root = root
        self.root.title("Kick Chat Auto — Opera GX")
        self.root.geometry("520x590")
        self.root.resizable(False, False)

        self.running = False
        self.worker = None
        self.chat_position = None
        self.next_send_at = None
        self.lock = threading.Lock()

        tk.Label(root, text="Kick Chat Auto", font=("Segoe UI", 18, "bold")).pack(pady=(14, 2))
        tk.Label(root, text="COMENTAR EM QUALQUER LIVE.", font=("Segoe UI", 10)).pack()

        pos_frame = tk.LabelFrame(root, text="1. Campo de mensagem do chat", padx=10, pady=8)
        pos_frame.pack(fill="x", padx=14, pady=12)

        self.pos_label = tk.Label(pos_frame, text="Posição não definida", fg="#a33")
        self.pos_label.pack(anchor="w")
        tk.Button(pos_frame, text="Capturar posição do chat (5 segundos)", command=self.capture_position).pack(anchor="w", pady=6)
        tk.Label(pos_frame, text="Ao clicar, mova o mouse para dentro da caixa onde você digita no chat.").pack(anchor="w")

        interval_frame = tk.Frame(root)
        interval_frame.pack(fill="x", padx=18, pady=3)
        tk.Label(interval_frame, text="Intervalo entre mensagens (minutos):").pack(side="left")
        self.interval = tk.StringVar(value="10")
        tk.Entry(interval_frame, textvariable=self.interval, width=6).pack(side="left", padx=8)

        tk.Label(root, text="2. Mensagens (uma por linha)", font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(12, 3))
        self.messages = tk.Text(root, height=9, width=58, font=("Consolas", 10))
        self.messages.pack(padx=18)
        self.messages.insert("1.0", "GG\nGGS\nEasy\nBoa!\nKKKKK\nBrabo demais\nEssa foi boa")

        buttons = tk.Frame(root)
        buttons.pack(pady=14)
        self.start_button = tk.Button(buttons, text="Iniciar", width=12, bg="#238636", fg="white", command=self.start)
        self.start_button.pack(side="left", padx=5)
        self.pause_button = tk.Button(buttons, text="Parar", width=12, state="disabled", command=self.stop)
        self.pause_button.pack(side="left", padx=5)
        self.test_button = tk.Button(buttons, text="Enviar teste", width=12, command=self.send_test)
        self.test_button.pack(side="left", padx=5)

        self.status = tk.Label(root, text="Status: aguardando configuração", font=("Segoe UI", 10, "bold"))
        self.status.pack(pady=(3, 2))
        self.countdown = tk.Label(root, text="Próximo envio: —")
        self.countdown.pack()
        tk.Label(root, text="O programa só envia enquanto estiver rodando. Não envia mensagens ao abrir.", fg="#666").pack(pady=12)

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.refresh_countdown()

    def capture_position(self):
        if pyautogui is None:
            messagebox.showerror("Dependência ausente", "Instale o PyAutoGUI com: py -m pip install pyautogui")
            return
        self.status.config(text="Status: mova o mouse para a caixa do chat...")
        self.root.after(5000, self.finish_capture)

    def finish_capture(self):
        self.chat_position = pyautogui.position()
        self.pos_label.config(text=f"Posição definida: X={self.chat_position.x}, Y={self.chat_position.y}", fg="green")
        self.status.config(text="Status: posição capturada")

    def get_messages(self):
        return [line.strip() for line in self.messages.get("1.0", "end").splitlines() if line.strip()]

    def send_message(self, message):
        if self.chat_position is None:
            raise RuntimeError("Capture primeiro a posição da caixa de mensagem do chat.")
        pyautogui.click(self.chat_position.x, self.chat_position.y)
        time.sleep(0.25)
        pyautogui.write(message, interval=0.04)
        pyautogui.press("enter")

    def send_test(self):
        if pyautogui is None:
            messagebox.showerror("Dependência ausente", "Instale o PyAutoGUI com: py -m pip install pyautogui")
            return
        if not self.get_messages():
            messagebox.showwarning("Mensagens", "Adicione pelo menos uma mensagem.")
            return
        try:
            self.send_message(random.choice(self.get_messages()))
            self.status.config(text="Status: mensagem de teste enviada")
        except Exception as e:
            messagebox.showerror("Não foi possível enviar", str(e))

    def start(self):
        if pyautogui is None:
            messagebox.showerror("Dependência ausente", "No terminal, execute: py -m pip install pyautogui")
            return
        if self.chat_position is None:
            messagebox.showwarning("Configuração", "Capture a posição da caixa de mensagem primeiro.")
            return
        if not self.get_messages():
            messagebox.showwarning("Mensagens", "Adicione pelo menos uma mensagem.")
            return
        try:
            minutes = float(self.interval.get().replace(",", "."))
            if minutes < 10:
                messagebox.showwarning("Intervalo", "Use um intervalo de pelo menos 10 minutos.")
                return
        except ValueError:
            messagebox.showwarning("Intervalo", "Digite um número válido de minutos.")
            return

        self.running = True
        self.next_send_at = time.time() + minutes * 60
        self.start_button.config(state="disabled")
        self.pause_button.config(state="normal")
        self.status.config(text="Status: automação ativa — primeira mensagem no intervalo definido")
        self.worker = threading.Thread(target=self.send_loop, daemon=True)
        self.worker.start()
        self.refresh_countdown()

    def send_loop(self):
        while self.running:
            remaining = self.next_send_at - time.time()
            if remaining > 0:
                time.sleep(min(1, remaining))
                continue
            if not self.running:
                break
            choices = self.get_messages()
            if not choices:
                self.root.after(0, self.stop)
                break
            try:
                self.send_message(random.choice(choices))
                self.root.after(0, lambda: self.status.config(text="Status: última mensagem enviada"))
            except Exception as e:
                self.root.after(0, lambda err=str(e): self.status.config(text=f"Erro: {err}"))
                self.root.after(0, self.stop)
                break
            try:
                minutes = float(self.interval.get().replace(",", "."))
            except ValueError:
                minutes = 10
            self.next_send_at = time.time() + minutes * 60

    def stop(self):
        self.running = False
        self.start_button.config(state="normal")
        self.pause_button.config(state="disabled")
        self.status.config(text="Status: automação parada")
        self.countdown.config(text="Próximo envio: —")

    def refresh_countdown(self):
        if self.running and self.next_send_at:
            remaining = max(0, int(self.next_send_at - time.time()))
            mins, secs = divmod(remaining, 60)
            self.countdown.config(text=f"Próximo envio em: {mins:02d}:{secs:02d}")
        if self.root.winfo_exists():
            self.root.after(500, self.refresh_countdown)

    def close(self):
        self.running = False
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = KickChatBot(root)
    root.mainloop()
