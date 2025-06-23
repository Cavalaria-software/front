# projeto (cópia)/interface/telas/dashboard_widgets/agenda_widget.py

import customtkinter as ctk

class AgendaWidget(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color=("#EAEAEA", "#333333"), corner_radius=10)
        self.controller = controller

        ctk.CTkLabel(self, text="Próximos Eventos", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10, padx=15, anchor="w")
        
        self.events_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.events_frame.pack(fill="both", expand=True, padx=15, pady=5)

    def load_data(self):
        for widget in self.events_frame.winfo_children():
            widget.destroy()

        try:
            # CORREÇÃO: Usa o método mais eficiente 'get_proximos_eventos'
            eventos = self.controller.api.get_proximos_eventos(self.controller.token)
            
            if eventos:
                # O backend já retorna os próximos eventos, então pegamos os 5 primeiros
                for evento in eventos[:5]:
                    event_text = f"🗓️ {evento.get('data_inicio', '')}: {evento.get('titulo', 'Evento sem título')}"
                    ctk.CTkLabel(self.events_frame, text=event_text).pack(anchor="w", pady=2)
            else:
                ctk.CTkLabel(self.events_frame, text="Nenhum evento próximo.").pack(anchor="w")
        except Exception as e:
            ctk.CTkLabel(self.events_frame, text="Não foi possível carregar a agenda.", text_color="red").pack(anchor="w")
            print(f"Erro ao carregar widget da agenda: {e}")