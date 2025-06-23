import customtkinter as ctk

class LoginView(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller

        # --- Widgets ---
        # (Assume que self.controller.logo_image é carregado no app.py)
        logo_label = ctk.CTkLabel(self, image=self.controller.logo_image, text="")
        logo_label.pack(pady=(100, 20))

        self.email_entry = ctk.CTkEntry(
            self, placeholder_text="Email", width=350, height=45,
            border_color="#6e5a4f", fg_color="#FFE8D0", text_color="black",
            font=ctk.CTkFont(size=14)
        )
        self.email_entry.pack(pady=10)

        self.senha_entry = ctk.CTkEntry(
            self, placeholder_text="Senha", show="*", width=350, height=45,
            border_color="#6e5a4f", fg_color="#FFE8D0", text_color="black",
            font=ctk.CTkFont(size=14)
        )
        self.senha_entry.pack(pady=10)

        login_button = ctk.CTkButton(
            self, text="Entrar", command=self.login, width=350, height=45,
            fg_color="#653302", hover_color="#5a4b41", font=ctk.CTkFont(size=16, weight="bold")
        )
        login_button.pack(pady=30)

        self.message_label = ctk.CTkLabel(self, text="", text_color="#ff5252")
        self.message_label.pack()

    def login(self, event=None):
        """
        Executa a tentativa de login, armazena os dados do usuário e navega para a tela principal.
        """
        usuario = self.email_entry.get()
        senha = self.senha_entry.get()

        if not usuario or not senha:
            self.message_label.configure(text="Usuário e senha são obrigatórios.", text_color="#ff5252")
            return

        # SUGESTÃO APLICADA: Fornece feedback visual de carregamento
        self.message_label.configure(text="Entrando...", text_color="gray")
        self.update_idletasks()

        # Chama a API para fazer o login
        response_data = self.controller.api.login(usuario, senha)
            
        # Verifica se o login foi bem-sucedido
        if response_data and 'access' in response_data:
            # CORREÇÃO APLICADA: Armazena o token e os dados do usuário corretamente
            self.controller.token = response_data['access']
            self.controller.user_data = {
                'first_name': response_data.get('name'),
                'perfil': response_data.get('perfil')
            }
            
            # Limpa a mensagem de status
            self.message_label.configure(text="")

            # Chama o método on_show da tela principal para configurar o menu
            main_frame = self.controller.frames["MainView"]
            main_frame.on_show() 
            
            # Muda para a tela principal
            self.controller.show_frame("MainView")
        else:
            # Em caso de falha, limpa os dados e mostra a mensagem de erro
            self.controller.token = None
            self.controller.user_data = {}
            self.message_label.configure(text="Credenciais inválidas. Tente novamente.", text_color="#ff5252")