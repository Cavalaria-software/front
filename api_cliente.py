# projeto2 (cópia)/interface/api_cliente.py

import requests
import json

class ApiClient:
    def __init__(self, base_url="http://127.0.0.1:8000/api"):
        self.base_url = base_url
        self.headers = {"Content-Type": "application/json"}

    def _get_auth_headers(self, token):
        """Retorna os headers de autenticação com o token JWT."""
        return {
            **self.headers,
            "Authorization": f"Bearer {token}"
        }

    def login(self, email, password):
        """Envia credenciais para o endpoint de login."""
        try:
            response = requests.post(f"{self.base_url}/accounts/login/", json={"email": email, "password": password})
            if response.status_code == 200:
                return response.json()
            return None
        except requests.exceptions.RequestException as e:
            print(f"Erro de conexão no login: {e}")
            return None

    # --- ANIMAIS (Cadastro/Catálogo) ---
    def listar_animais(self, token):
        """Busca a lista de todos os animais no backend."""
        try:
            response = requests.get(f"{self.base_url}/cadastro/animais/", headers=self._get_auth_headers(token))
            return response.json() if response.status_code == 200 else []
        except requests.exceptions.RequestException as e:
            print(f"Erro ao listar animais: {e}")
            return []

    def cadastrar_animal(self, animal_data, files, token):
        """Envia os dados de um novo animal para a API, incluindo imagens."""
        try:
            # Para upload de arquivos, não definimos o 'Content-Type'.
            # A biblioteca 'requests' faz isso automaticamente como 'multipart/form-data'.
            headers = {"Authorization": f"Bearer {token}"}

            response = requests.post(
                f"{self.base_url}/cadastro/animais/",
                data=animal_data,
                files=files,  # Passa os arquivos para a requisição
                headers=headers
            )
            
            # Lança uma exceção para respostas com erro (4xx ou 5xx)
            response.raise_for_status()  
            
            return response.json()
        
        except requests.exceptions.HTTPError as http_err:
            print(f"Erro HTTP ao cadastrar animal: {http_err}")
            # Tenta mostrar o erro vindo da API para facilitar a depuração
            try:
                print(f"Resposta do servidor: {http_err.response.json()}")
                return {"error": "HTTP Error", "details": http_err.response.json()}
            except ValueError:
                print(f"Resposta do servidor (não JSON): {http_err.response.text}")
                return {"error": "HTTP Error", "details": http_err.response.text}

        except requests.exceptions.RequestException as e:
            print(f"Erro de conexão ao cadastrar animal: {e}")
            return {"error": "Connection Error", "details": str(e)}


    # --- AGENDA ---
    def get_eventos(self, token, ano=None, mes=None):
        
        """Lista eventos da agenda, com filtro opcional por ano e mês."""
        params = {}
        if ano: params['year'] = ano
        if mes: params['month'] = mes

        try:
            response = requests.get(
                f"{self.base_url}/agenda/eventos/",
                headers=self._get_auth_headers(token),
                params=params
            )
            return response.json() if response.status_code == 200 else []
        except requests.exceptions.RequestException as e:
            print(f"Erro ao listar eventos da agenda: {e}")
            return []
    
    def get_animais(self, token):
        """
        Busca a lista de todos os animais da empresa.
        """
        url = f"{self.base_url}/cadastro/animais/"
        headers = {'Authorization': f'Bearer {token}'}
        try:
            # Faz a requisição GET diretamente com a biblioteca requests
            response = requests.get(url, headers=headers)
            
            # Verifica se a requisição foi bem-sucedida (código 2xx)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Erro ao buscar animais: {response.status_code} - {response.text}")
                return None # Retorna None em caso de erro
        except requests.exceptions.RequestException as e:
            print(f"Erro de conexão ao buscar animais: {e}")
            return None
    
    def create_evento(self, evento_data, token):
        """Cria um novo evento na agenda."""
        try:
            response = requests.post(
                f"{self.base_url}/agenda/eventos/",
                json=evento_data,
                headers=self._get_auth_headers(token)
            )
            response.raise_for_status()  # Levanta um erro para respostas 4xx ou 5xx
            return response.json()
        except requests.exceptions.HTTPError as http_err:
            print(f"Erro HTTP ao criar evento: {http_err.response.text}")
            try:
                # Tenta retornar o JSON do erro enviado pelo backend
                return {"error": "HTTP Error", "details": http_err.response.json()}
            except ValueError:
                # Se o erro não for JSON, retorna o texto do erro
                return {"error": "HTTP Error", "details": http_err.response.text}
        except requests.exceptions.RequestException as e:
            # CORREÇÃO APLICADA AQUI
            # Garante que um dicionário de erro seja retornado em caso de falha de conexão
            print(f"Erro de conexão ao criar evento: {e}")
            return {"error": "Connection Error", "details": "Não foi possível conectar ao servidor. Verifique sua conexão e tente novamente."}


    def get_proximos_eventos(self, token):
        """Busca apenas os próximos eventos da API."""
        try:
            response = requests.get(
                f"{self.base_url}/agenda/eventos/proximos/",
                headers=self._get_auth_headers(token)
            )
            return response.json() if response.status_code == 200 else []
        except requests.exceptions.RequestException as e:
            print(f"Erro ao buscar próximos eventos: {e}")
            return []

    
    # --- SAÚDE ---
    def get_historico_saude(self, animal_id, token):
        """Busca o histórico de saúde consolidado de um animal."""
        try:
            response = requests.get(
                f"{self.base_url}/saude/historico/{animal_id}/",
                headers=self._get_auth_headers(token)
            )
            response.raise_for_status()  # Levanta HTTPError para 4xx/5xx responses
            return response.json()
        except requests.exceptions.HTTPError as http_err:
            print(f"Erro HTTP ao buscar histórico de saúde: {http_err}")
            try:
                return {"error": "HTTP Error", "details": http_err.response.json()}
            except ValueError:
                return {"error": "HTTP Error", "details": http_err.response.text}
        except requests.exceptions.RequestException as e:
            print(f"Erro de conexão ao buscar histórico de saúde: {e}")
            return {"error": "Connection Error", "details": str(e)}

    # NOVO MÉTODO PARA CRIAR REGISTROS DE SAÚDE
    def create_saude_record(self, endpoint_suffix, record_data, token, files=None):
        """
        Cria um novo registro de saúde (Vacina, Consulta, Exame, Procedimento, Prescrição).
        endpoint_suffix: Ex: "/saude/vacinas/", "/saude/consultas/"
        record_data: Dicionário com os dados do registro.
        files: Dicionário de arquivos para upload (apenas para Exame, se aplicável).
        """
        try:
            url = f"{self.base_url}{endpoint_suffix}"
            headers = self._get_auth_headers(token)
            
            if files: # Se há arquivos, use multipart/form-data
                # Remover 'Content-Type' do header para requests gerenciar automaticamente
                # para multipart/form-data.
                headers.pop("Content-Type", None) 
                response = requests.post(url, data=record_data, files=files, headers=headers)
            else:
                response = requests.post(url, json=record_data, headers=headers)
            
            response.raise_for_status() # Levanta HTTPError para 4xx/5xx responses
            return response.json()
        except requests.exceptions.HTTPError as http_err:
            print(f"Erro HTTP ao criar registro de saúde ({endpoint_suffix}): {http_err}")
            try:
                error_details = http_err.response.json()
            except ValueError:
                error_details = http_err.response.text
            return {"error": "HTTP Error", "details": error_details}
        except requests.exceptions.RequestException as e:
            print(f"Erro de conexão ao criar registro de saúde ({endpoint_suffix}): {e}")
            return {"error": "Connection Error", "details": str(e)}


    # --- RELATÓRIOS ---
    def gerar_relatorio_pdf(self, animal_id, ano, mes, token):
        """
        Chama o endpoint do backend para gerar um relatório PDF.
        Retorna o conteúdo binário do PDF.
        """
        try:
            params = {'ano': ano, 'mes': mes}
            response = requests.get(
                f"{self.base_url}/relatorios/animal/{animal_id}/",
                headers=self._get_auth_headers(token),
                params=params,
                stream=True
            )
            response.raise_for_status()
            return response.content
        except requests.exceptions.HTTPError as http_err:
            print(f"Erro HTTP ao gerar relatório PDF: {http_err}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"Erro de conexão ao gerar relatório PDF: {e}")
            return None

    # --- FINANÇAS ---
    def listar_lancamentos(self, token):
        """Lista todos os lançamentos financeiros da empresa."""
        try:
            response = requests.get(
                f"{self.base_url}/financas/lancamentos/",
                headers=self._get_auth_headers(token)
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Erro ao listar lançamentos financeiros: {e}")
            return []
        
    def get_resumo_financeiro(self, token):
        """Busca o resumo financeiro (totais e saldo) da API."""
        try:
            response = requests.get(
                f"{self.base_url}/financas/resumo/",
                headers=self._get_auth_headers(token)
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Erro ao buscar resumo financeiro: {e}")
            return None

    def get_categorias(self, token, tipo=None):
        """Busca as categorias, opcionalmente filtrando por tipo ('RECEITA' ou 'DESPESA')."""
        params = {}
        if tipo:
            params['tipo'] = tipo
        try:
            response = requests.get(
                f"{self.base_url}/financas/categorias/",
                headers=self._get_auth_headers(token),
                params=params
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Erro ao buscar categorias: {e}")
            return []

    def create_lancamento(self, lancamento_data, token, files=None):
        """Cria um novo lançamento financeiro."""
        try:
            url = f"{self.base_url}/financas/lancamentos/"
        
        # Inicia apenas com o header de autorização.
            headers = {"Authorization": f"Bearer {token}"}

        # Se houver arquivos, a requisição será 'multipart/form-data'.
        # O 'requests' gerencia o Content-Type automaticamente.
        # Os dados do lançamento são enviados no parâmetro 'data'.
            if files:
                response = requests.post(url, data=lancamento_data, files=files, headers=headers)
        
        # Se NÃO houver arquivos, a requisição deve ser 'application/json'.
        # Os dados do lançamento devem ser enviados no parâmetro 'json'.
            else:
                headers["Content-Type"] = "application/json"
                response = requests.post(url, json=lancamento_data, headers=headers)

            response.raise_for_status() # Levanta um erro para respostas 4xx ou 5xx
            return response.json()
    
        except requests.exceptions.HTTPError as http_err:
            print(f"Erro HTTP ao criar lançamento: {http_err}")
            try:
                error_details = http_err.response.json()
                print(f"Detalhes do erro: {error_details}")
            except ValueError:
                error_details = http_err.response.text
                print(f"Detalhes do erro (não JSON): {error_details}")
            return {"error": "HTTP Error", "details": error_details}
    
        except requests.exceptions.RequestException as e:
            print(f"Erro de conexão ao criar lançamento: {e}")
            return {"error": "Connection Error", "details": str(e)}

    # --- TREINAMENTO ---
    def listar_sessoes_por_animal(self, animal_id, token):
        """Lista sessões de treino para um animal específico."""
        try:
            # Primeiro, encontrar o plano de treino do animal
            planos_response = requests.get(
                f"{self.base_url}/treino/planos/?animal={animal_id}",
                headers=self._get_auth_headers(token)
            )
            planos_response.raise_for_status()
            planos = planos_response.json()

            if not planos:
                print(f"Nenhum plano de treino encontrado para o animal {animal_id}.")
                return []

            # Assumindo que um animal tem apenas um plano ativo por vez, pegamos o primeiro da lista.
            plano_id = planos[0]['id']

            # Agora, buscar as sessões DENTRO do plano de treino específico
            sessoes_response = requests.get(
                f"{self.base_url}/treino/planos/{plano_id}/sessoes/",
                headers=self._get_auth_headers(token)
            )
            sessoes_response.raise_for_status()
            return sessoes_response.json()

        except requests.exceptions.HTTPError as http_err:
            # Tratamento de erro mais específico para HTTP
            print(f"Erro HTTP ao listar sessões de treino: {http_err}")
            return []
        except requests.exceptions.RequestException as e:
            # Tratamento para outros erros de conexão
            print(f"Erro de conexão ao listar sessões de treino: {e}")
            return []

    def criar_sessao_treino(self, sessao_data, token):
        """Cria uma nova sessão de treino."""
        try:
            planos_response = requests.get(
                f"{self.base_url}/treino/planos/?animal={sessao_data['animal']}",
                headers=self._get_auth_headers(token)
            )
            planos_response.raise_for_status()
            planos = planos_response.json()
            
            if not planos:
                print("Nenhum plano de treino encontrado para o animal.")
                return None

            plano_id = planos[0]['id'] 
            
            sessao_data_for_api = sessao_data.copy()
            del sessao_data_for_api['animal']
            sessao_data_for_api['plano_treino'] = plano_id

            response = requests.post(
                f"{self.base_url}/treino/planos/{plano_id}/sessoes/",
                json=sessao_data_for_api,
                headers=self._get_auth_headers(token)
            )
            response.raise_for_status()
            return response
        except requests.exceptions.HTTPError as http_err:
            print(f"Erro HTTP ao criar sessão de treino: {http_err}")
            try:
                return {"error": "HTTP Error", "details": http_err.response.json()}
            except ValueError:
                return {"error": "HTTP Error", "details": http_err.response.text}
        except requests.exceptions.RequestException as e:
            print(f"Erro de conexão ao criar sessão de treino: {e}")
            return None