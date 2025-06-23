# interface_design/app.py

import customtkinter as ctk
from PIL import Image
import os
from telas.login import LoginView
from telas.main import MainView
from api_cliente import ApiClient

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Cavalaria - Sistema de Gestão")
        self.geometry("1200x720")
        self.center_window()

        # --- Carregar Assets ---
        # Garante que os caminhos para as imagens funcionem corretamente
        assets_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
        self.bg_image = ctk.CTkImage(Image.open(os.path.join(assets_path, "telafundo.png")), size=(3000, 2000))
        self.logo_image = ctk.CTkImage(Image.open(os.path.join(assets_path, "logo.png")), size=(500, 500))
        self.small_logo_image = ctk.CTkImage(Image.open(os.path.join(assets_path, "logo.png")), size=(80, 80))


        # CAMADA 1: Label para o background
        self.bg_label = ctk.CTkLabel(self, image=self.bg_image, text="")
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        
        # --- Lógica da Aplicação ---
        self.api = ApiClient()
        self.token = None
        self.user_data = {}

        # CAMADA 2: Container transparente para os frames
        # Ele fica por cima do background, permitindo que a imagem apareça através dele.
        self.container = ctk.CTkFrame(self, fg_color="#944B00")      # MUDANÇA 1: O "pai" do container é 'self'
        self.container.place(x=0, y=0, relwidth=1, relheight=1) # MUDANÇA 2: Usar .place() ao invés de .pack()

        # --- Criação dos Frames ---
        self.frames = {}
        self._create_frame(LoginView)
        self._create_frame(MainView)
        
        self.show_frame("LoginView")

    def _create_frame(self, FrameClass):
        frame = FrameClass(self.container, self)
        self.frames[FrameClass.__name__] = frame
        frame.place(relx=0, rely=0, relwidth=1, relheight=1)

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        
    def center_window(self):
        """Centraliza a janela na tela."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

if __name__ == "__main__":
    app = App()
    app.mainloop()