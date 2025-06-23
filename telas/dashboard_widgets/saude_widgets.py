# interface_design/telas/dashboard_widgets/saude_alertas_widget.py

import customtkinter as ctk

class SaudeAlertasWidget(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=("#EAEAEA", "#333333"), corner_radius=10)
        self.controller = controller

        ctk.CTkLabel(self, text="Alertas de Saúde", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10, padx=15, anchor="w")
        
        self.alerts_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.alerts_frame.pack(fill="both", expand=True, padx=15, pady=5)
        
    def load_data(self):
        # Limpa o frame
        for widget in self.alerts_frame.winfo_children():
            widget.destroy()
        
        # --- Lógica de Exemplo (o ideal é ter um endpoint específico para alertas no backend) ---
        # Por enquanto, vamos apenas simular.
        ctk.CTkLabel(self.alerts_frame, text="💉 Animal 'Faisão' - Vacina Antirrábica vencida.").pack(anchor="w", pady=2)
        ctk.CTkLabel(self.alerts_frame, text="🌡️ Animal 'Estrela' - Consulta de rotina agendada para amanhã.").pack(anchor="w", pady=2)