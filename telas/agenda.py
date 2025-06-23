#interface/telas/agenda.py

import customtkinter as ctk
import calendar
from datetime import datetime, timedelta
from tkinter import messagebox

class AgendaFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, fg_color="transparent")
        self.controller = controller
        
        self.current_date = datetime.now()
        self.events_by_day = {}
        
        # --- Layout e Widgets ---
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        calendar_bg_frame = ctk.CTkFrame(self, fg_color=("#F2F2F2", "#2B2B2B"), corner_radius=10)
        calendar_bg_frame.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(10,5), pady=10)
        calendar_bg_frame.grid_rowconfigure(1, weight=1)
        calendar_bg_frame.grid_columnconfigure(0, weight=1)

        nav_frame = ctk.CTkFrame(calendar_bg_frame, fg_color="transparent")
        nav_frame.grid(row=0, column=0, pady=10, padx=20, sticky="ew")
        
        prev_button = ctk.CTkButton(nav_frame, text="<", width=50, command=self.prev_month)
        prev_button.pack(side="left")

        self.month_year_label = ctk.CTkLabel(nav_frame, text="", font=ctk.CTkFont(size=20, weight="bold"))
        self.month_year_label.pack(side="left", expand=True)

        next_button = ctk.CTkButton(nav_frame, text=">", width=50, command=self.next_month)
        next_button.pack(side="right")

        self.calendar_frame = ctk.CTkFrame(calendar_bg_frame, fg_color="transparent")
        self.calendar_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        details_frame = ctk.CTkFrame(self, fg_color=("#F2F2F2", "#2B2B2B"))
        details_frame.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(5,10), pady=10)

        ctk.CTkLabel(details_frame, text="Eventos do Dia", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        self.details_scroll_frame = ctk.CTkScrollableFrame(details_frame, fg_color="transparent")
        self.details_scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

        create_event_button = ctk.CTkButton(details_frame, text="Criar Novo Evento", command=self.open_create_event_dialog)
        create_event_button.pack(side="bottom", fill="x", padx=10, pady=10)

    def draw_calendar(self):
        for widget in self.calendar_frame.winfo_children():
            widget.destroy()

        self.month_year_label.configure(text=self.current_date.strftime("%B %Y").title())
        self.fetch_events()

        days_of_week = ["Dom", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb"]
        for i, day in enumerate(days_of_week):
            self.calendar_frame.grid_columnconfigure(i, weight=1)
            ctk.CTkLabel(self.calendar_frame, text=day, font=ctk.CTkFont(weight="bold")).grid(row=0, column=i, pady=5)

        cal = calendar.monthcalendar(self.current_date.year, self.current_date.month)
        for r, week in enumerate(cal, start=1):
            self.calendar_frame.grid_rowconfigure(r, weight=1)
            for c, day in enumerate(week):
                if day == 0:
                    continue
                
                day_frame = ctk.CTkFrame(self.calendar_frame, border_width=1, corner_radius=5)
                day_frame.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)
                
                label_color = "white" if datetime.now().day == day and datetime.now().month == self.current_date.month else ("#000000", "#FFFFFF")
                ctk.CTkLabel(day_frame, text=str(day), text_color=label_color).pack(anchor="ne", padx=5)

                # Ordena os eventos pela hora_inicio que agora vem separada
                events_on_day = sorted(self.events_by_day.get(day, []), key=lambda x: x.get('hora_inicio', '00:00:00'))
                
                if events_on_day:
                    day_frame.configure(fg_color="#6e5a4f")
                    for event in events_on_day[:2]: 
                        try:
                            # CORRIGIDO: A hora agora vem direto do campo 'hora_inicio'
                            event_time = datetime.strptime(event.get('hora_inicio', '00:00'), '%H:%M:%S').strftime('%H:%M') if event.get('hora_inicio') else '??:??'
                            event_text = f"{event_time} - {event.get('titulo', 'Sem Título')}"
                            ctk.CTkLabel(day_frame, text=event_text, font=ctk.CTkFont(size=10)).pack(padx=5, pady=1, fill='x', anchor='w')
                        except (ValueError, KeyError):
                            ctk.CTkLabel(day_frame, text=event.get('titulo', 'Sem Título'), font=ctk.CTkFont(size=10)).pack(padx=5, pady=1, fill='x', anchor='w')
                
                day_frame.bind("<Button-1>", lambda e, d=day: self.on_day_click(d))
                for child in day_frame.winfo_children():
                    child.bind("<Button-1>", lambda e, d=day: self.on_day_click(d))

    def fetch_events(self):
        events = self.controller.api.get_eventos(self.controller.token, self.current_date.year, self.current_date.month)
        
        self.events_by_day.clear()
        if events:
            for event in events:
                try:
                    # CORRIGIDO: Combina a data e a hora recebidas da API em um objeto datetime
                    event_date = datetime.fromisoformat(f"{event['data_inicio']}T{event.get('hora_inicio', '00:00:00')}")
                    day = event_date.day
                    if day not in self.events_by_day:
                        self.events_by_day[day] = []
                    self.events_by_day[day].append(event)
                except (ValueError, KeyError) as e:
                    print(f"Erro ao processar evento: {e} - Evento: {event}")
    
    def on_day_click(self, day):
        for widget in self.details_scroll_frame.winfo_children():
            widget.destroy()
        
        events = sorted(self.events_by_day.get(day, []), key=lambda x: x.get('hora_inicio', '00:00:00'))
        if not events:
            ctk.CTkLabel(self.details_scroll_frame, text=f"Nenhum evento para o dia {day}.").pack(pady=10)
            return
        
        for event in events:
            try:
                # CORRIGIDO: A hora de início e fim agora vem de seus próprios campos
                start_time = datetime.strptime(event.get('hora_inicio', '00:00'), '%H:%M:%S').strftime('%H:%M') if event.get('hora_inicio') else ''
                end_time_str = ""
                if event.get('data_fim') and event.get('hora_fim'):
                    end_time = datetime.strptime(event.get('hora_fim', '00:00'), '%H:%M:%S').strftime('%H:%M')
                    end_time_str = f"às {end_time}"
                
                time_info = f"Horário: {start_time} {end_time_str}"
            except (ValueError, KeyError):
                time_info = "Horário não especificado"

            card = ctk.CTkFrame(self.details_scroll_frame, fg_color=("gray85", "gray20"))
            ctk.CTkLabel(card, text=event.get('titulo', 'Sem Título'), font=ctk.CTkFont(weight="bold")).pack(anchor="w", padx=10, pady=(5,0))
            ctk.CTkLabel(card, text=time_info, font=ctk.CTkFont(size=12)).pack(anchor="w", padx=10)
            ctk.CTkLabel(card, text=event.get('descricao', 'Sem Descrição'), wraplength=250, justify="left").pack(anchor="w", padx=10, pady=(0,5))
            card.pack(fill="x", pady=5)

    def open_create_event_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Criar Novo Evento")
        dialog.geometry("450x650")
        dialog.transient(self)

        dialog.grid_rowconfigure(0, weight=1)
        dialog.grid_columnconfigure(0, weight=1)

        scroll_frame = ctk.CTkScrollableFrame(dialog)
        scroll_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        scroll_frame.grid_columnconfigure(0, weight=1)

        entries = {}
        
        animais = self.controller.api.get_animais(self.controller.token)
        animal_map = {}
        animal_nomes = ["Nenhum"]
        if animais:
            for animal in animais:
                animal_map[animal['nome']] = animal['id']
                animal_nomes.append(animal['nome'])

        ctk.CTkLabel(scroll_frame, text="Animal Relacionado (Opcional):").pack(padx=10, pady=(10, 0), anchor="w")
        animal_combobox = ctk.CTkComboBox(scroll_frame, values=animal_nomes)
        animal_combobox.pack(padx=10, pady=(0, 10), fill="x")
        animal_combobox.set("Nenhum")

        ctk.CTkLabel(scroll_frame, text="Tipo de Evento:").pack(padx=10, pady=(10, 0), anchor="w")
        tipos_de_evento = [
            "competição", "veterinario", "manutencao",
            "retorno_matriz", "visita_tecnica", "outro"
        ]
        tipo_evento_combobox = ctk.CTkComboBox(scroll_frame, values=tipos_de_evento)
        tipo_evento_combobox.pack(padx=10, pady=(0, 10), fill="x")
        tipo_evento_combobox.set(tipos_de_evento[0])

        fields = {
            "titulo": "Título",
            "descricao": "Descrição",
            "local": "Local do Evento",
            "data_inicio": "Data Início (AAAA-MM-DD)",
            "hora_inicio": "Hora Início (HH:MM)",
            "data_fim": "Data Fim (Opcional)",
            "hora_fim": "Hora Fim (Opcional)"
        }

        for name, placeholder in fields.items():
            ctk.CTkLabel(scroll_frame, text=placeholder).pack(padx=10, pady=(10, 0), anchor="w")
            entry = ctk.CTkEntry(scroll_frame)
            if "Data" in placeholder and "Fim" not in placeholder:
                entry.insert(0, self.current_date.strftime('%Y-%m-%d'))
            if "Hora" in placeholder and "Fim" not in placeholder:
                entry.insert(0, "09:00")
            entry.pack(padx=10, pady=(0, 10), fill="x")
            entries[name] = entry
        
        def save():
            data = {key: entry.get() for key, entry in entries.items()}
            data['tipo_evento'] = tipo_evento_combobox.get()
            
            animal_selecionado = animal_combobox.get()
            if animal_selecionado and animal_selecionado != "Nenhum":
                data['animal_relacionado'] = animal_map.get(animal_selecionado)
            else:
                data['animal_relacionado'] = None

            # CORRIGIDO: Valida os formatos de data e hora e os envia separadamente
            try:
                if not data.get('data_inicio') or not data.get('hora_inicio'):
                    messagebox.showerror("Erro de Validação", "Data de início e Hora de início são obrigatórias.", parent=dialog)
                    return
                
                datetime.strptime(data['data_inicio'], '%Y-%m-%d')
                datetime.strptime(data['hora_inicio'], '%H:%M')

                if data.get('data_fim'):
                    datetime.strptime(data['data_fim'], '%Y-%m-%d')
                else:
                    data['data_fim'] = None

                if data.get('hora_fim'):
                    datetime.strptime(data['hora_fim'], '%H:%M')
                else:
                    data['hora_fim'] = None

            except ValueError:
                messagebox.showerror("Erro de Formato", "Verifique o formato da data (AAAA-MM-DD) e hora (HH:MM).", parent=dialog)
                return

            response = self.controller.api.create_evento(data, self.controller.token)
            
            if response and 'id' in response:
                messagebox.showinfo("Sucesso", "Evento criado com sucesso!", parent=dialog)
                dialog.destroy()
                self.draw_calendar()
            else:
                error_details = response.get('detail', response.get('details', 'Erro desconhecido ao salvar.'))
                if isinstance(error_details, dict):
                     error_details = "\\n".join([f"{k}: {v[0]}" for k, v in error_details.items()])
                messagebox.showerror("Erro ao Salvar", f"Não foi possível salvar:\\n{error_details}", parent=dialog)

        save_button = ctk.CTkButton(dialog, text="Salvar Evento", command=save)
        save_button.grid(row=1, column=0, padx=10, pady=(5, 10), sticky="ew")

        dialog.after(100, dialog.grab_set)

    def next_month(self):
        first_day = self.current_date.replace(day=1)
        self.current_date = first_day + timedelta(days=32)
        self.current_date = self.current_date.replace(day=1)
        self.draw_calendar()

    def prev_month(self):
        first_day = self.current_date.replace(day=1)
        self.current_date = first_day - timedelta(days=1)
        self.current_date = self.current_date.replace(day=1)
        self.draw_calendar()

    def on_show(self):
        self.current_date = datetime.now()
        self.draw_calendar()
        self.on_day_click(self.current_date.day)