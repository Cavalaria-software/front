# projeto (cópia)/interface/telas/dashboard.py

import customtkinter as ctk
from .dashboard_widgets.agenda_widget import AgendaWidget
from .dashboard_widgets.saude_widgets import SaudeAlertasWidget

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Título da tela
        self.welcome_label = ctk.CTkLabel(self, text="", font=ctk.CTkFont(size=18, weight="bold"))
        self.welcome_label.grid(row=0, column=0, padx=20, pady=20, sticky="w")
        
        # Container para os widgets
        self.widgets_container = ctk.CTkFrame(self, fg_color="transparent")
        self.widgets_container.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.widgets_container.grid_columnconfigure(0, weight=1)
        self.widgets_container.grid_columnconfigure(1, weight=1)

    def on_show(self):
        """
        Método chamado sempre que a tela do dashboard é exibida.
        Ele limpa a tela e carrega os widgets corretos para o perfil do usuário.
        """
        for widget in self.widgets_container.winfo_children():
            widget.destroy()

        user_name = self.controller.user_data.get('first_name', 'Usuário')
        # CORREÇÃO: A chave correta é 'perfil', não 'profile'
        user_profile = self.controller.user_data.get('perfil', '').upper()
        
        self.welcome_label.configure(text=f"Bem-vindo, {user_name}!")

        if user_profile == 'GESTOR':
            self.load_gestor_dashboard()
        elif user_profile == 'VETERINARIO':
            self.load_veterinario_dashboard()
        else:
            # Dashboard padrão para outros perfis
            self.load_default_dashboard()

    def load_gestor_dashboard(self):
        """Carrega os widgets específicos para o perfil Gestor."""
        # Agenda
        agenda = AgendaWidget(self.widgets_container, self.controller)
        agenda.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        # Alertas de Saúde
        saude = SaudeAlertasWidget(self.widgets_container, self.controller)
        saude.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        # Carregar dados nos widgets
        agenda.load_data()
        saude.load_data()

    def load_veterinario_dashboard(self):
        """Carrega os widgets específicos para o perfil Veterinário."""
        # Agenda
        agenda = AgendaWidget(self.widgets_container, self.controller)
        agenda.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # Alertas de Saúde
        saude = SaudeAlertasWidget(self.widgets_container, self.controller)
        saude.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        # Carregar dados nos widgets
        agenda.load_data()
        saude.load_data()
        
    def load_default_dashboard(self):
        """Carrega um dashboard padrão ou vazio."""
        label = ctk.CTkLabel(self.widgets_container, text="Dashboard em desenvolvimento para este perfil.")
        label.grid(row=0, column=0, padx=10, pady=10)