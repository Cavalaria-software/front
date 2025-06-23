# interface_design/telas/main_view.py

import customtkinter as ctk
# Importe as novas telas que vamos criar
from .dashboard import DashboardFrame
from .cadastro_animal import CadastroAnimalFrame
from .saude import SaudeFrame
from .financas import FinancasFrame
# Importe os placeholders
from .treinamento import TreinamentoFrame
from .agenda import AgendaFrame
from .relatorios import RelatoriosFrame


class MainView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar (Menu Lateral) ---
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#3a2d26")
        self.sidebar_frame.grid(row=0, column=0, sticky="nsw")

        logo_label = ctk.CTkLabel(self.sidebar_frame, image=self.controller.small_logo_image, text="")
        logo_label.pack(pady=20)
        
        title_label = ctk.CTkLabel(self.sidebar_frame, text="Menu Principal", font=ctk.CTkFont(size=20, weight="bold"))
        title_label.pack(pady=10, padx=20)
        
        # Botões do Menu baseados no MVP
        # CORREÇÃO: Removido o botão "Alimentação" que não tem tela implementada
        menu_buttons = {
            "Dashboard": lambda: self.show_content_frame("DashboardFrame"),
            "Animais": lambda: self.show_content_frame("CadastroAnimalFrame"),
            "Saúde": lambda: self.show_content_frame("SaudeFrame"),
            "Treinamento": lambda: self.show_content_frame("TreinamentoFrame"),
            "Agenda": lambda: self.show_content_frame("AgendaFrame"),
            "Finanças": lambda: self.show_content_frame("FinancasFrame"),
            "Relatórios": lambda: self.show_content_frame("RelatoriosFrame"),
            "Sair": self.logout,
        }

        for text, command in menu_buttons.items():
            button = ctk.CTkButton(
                self.sidebar_frame, text=text, command=command,
                fg_color="transparent", text_color="white",
                anchor="w", font=ctk.CTkFont(size=14),
                hover_color="#5a4b41"
            )
            button.pack(fill="x", padx=20, pady=5)

        # --- Content Area ---
        self.content_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)

        self.content_frames = {}
        # Adicione todas as telas, incluindo placeholders
        for F in (DashboardFrame, CadastroAnimalFrame, SaudeFrame, TreinamentoFrame, 
                  AgendaFrame, FinancasFrame, RelatoriosFrame):
            page_name = F.__name__
            frame = F(self.content_frame, self.controller)
            self.content_frames[page_name] = frame
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.show_content_frame("DashboardFrame")
        
    
    def on_show(self):
        """
        Garante que, ao fazer login, o dashboard seja exibido
        e atualizado com os dados do novo usuário.
        """
        self.show_content_frame("DashboardFrame")

    def show_content_frame(self, page_name):
            frame = self.content_frames[page_name]
        # Adiciona uma verificação para atualizar a tela quando ela for exibida
            if hasattr(frame, "on_show"):
               frame.on_show()
            frame.tkraise()

    def logout(self):
        self.controller.token = None
        # TODO: Chamar endpoint de logout/blacklist
        self.controller.show_frame("LoginView")