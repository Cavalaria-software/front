Olá! Seja bem-vindo(a) ao repositório do nosso sistema de gestão. Este README foi feito para te ajudar a entender o que acontece por trás das telas e como você pode colocar o projeto para rodar na sua máquina.

## **Sobre o Projeto**

Este é o frontend de um sistema de gestão desenvolvido em Python, utilizando a biblioteca `customtkinter` para a interface gráfica. Ele foi projetado para ser intuitivo e funcional, permitindo o gerenciamento de diversas áreas, como:

*   **Dashboard:** Uma visão geral e personalizada com base no perfil do usuário (Gestor ou Veterinário), exibindo alertas de saúde e próximos eventos.
*   **Gestão de Animais:** Funcionalidades para cadastrar novos animais, incluindo detalhes como nome, raça, data de nascimento e até mesmo uma imagem. Também permite visualizar uma lista dos animais já cadastrados.
*   **Saúde:** Um módulo completo para registrar e consultar o histórico de saúde dos animais, incluindo vacinas, consultas, exames, procedimentos e prescrições. Usuários com perfil de Veterinário podem adicionar novos registros.
*   **Treinamento:** Permite registrar e visualizar o histórico de sessões de treinamento para cada animal.
*   **Agenda:** Uma agenda interativa onde você pode visualizar eventos por mês, criar novos eventos e associá-los a animais específicos.
*   **Finanças:** Gerenciamento de receitas e despesas, com um resumo financeiro e a possibilidade de anexar comprovantes aos lançamentos.
*   **Relatórios:** Geração de relatórios em PDF para um animal específico, filtrados por mês e ano.

A comunicação com o backend é feita através de uma API REST, garantindo que os dados estejam sempre atualizados e centralizados.

## **Como Fazer o Projeto Rodar na Sua Máquina**

Para executar este frontend, você precisará ter o Python instalado e seguir alguns passos simples.

### **Pré-requisitos**

*   **Python 3.x:** Certifique-se de ter uma versão recente do Python instalada. Você pode baixar em [python.org](https://www.python.org/).
*   **Backend em Execução:** Este frontend depende de um backend para funcionar. Certifique-se de que o backend esteja rodando e acessível na URL configurada (por padrão, `http://127.0.0.1:8000/api`).

### **Passo a Passo**

1.  **Clone o Repositório:**
    Primeiro, você precisa baixar o código para a sua máquina. Abra o terminal ou prompt de comando e execute:

    ```bash
    git clone <URL_DO_SEU_REPOSITORIO>
    cd <NOME_DA_PASTA_DO_REPOSITORIO>
    ```

2.  **Crie um Ambiente Virtual (Recomendado):**
    É uma boa prática criar um ambiente virtual para isolar as dependências do projeto. Isso evita conflitos com outras instalações Python.

    ```bash
    python -m venv venv
    ```

3.  **Ative o Ambiente Virtual:**

    *   **No Windows:**
        ```bash
        .\venv\Scripts\activate
        ```
    *   **No macOS/Linux:**
        ```bash
        source venv/bin/activate
        ```

4.  **Instale as Dependências:**
    Com o ambiente virtual ativado, instale as bibliotecas necessárias. O projeto utiliza `customtkinter`, `Pillow` e `requests`.

    ```bash
    pip install customtkinter Pillow requests
    ```

5.  **Execute o Aplicativo:**
    Agora você pode iniciar o frontend. Navegue até a pasta principal do projeto (onde está o arquivo `app.py`) e execute:

    ```bash
    python app.py
    ```

    A janela do aplicativo deverá aparecer na sua tela.

## **Estrutura do Projeto**

O projeto está organizado da seguinte forma:

*   `app.py`: O ponto de entrada da aplicação, onde a janela principal é configurada e as diferentes telas são gerenciadas.
*   `api_cliente.py`: Contém a classe `ApiClient` responsável por toda a comunicação com o backend (login, listagem de animais, eventos, etc.).
*   `telas/`: Pasta que agrupa os arquivos de cada tela da aplicação (dashboard, cadastro de animais, saúde, finanças, etc.).
    *   `telas/dashboard_widgets/`: Contém os widgets específicos do dashboard.
*   `assets/`: Onde as imagens e outros recursos visuais são armazenados.

## **Observações Importantes**

*   **Credenciais de Acesso:** Para fazer login no sistema, você precisará de credenciais válidas que são gerenciadas pelo backend.
*   **Caminhos de Imagem:** O `app.py` carrega as imagens da pasta `assets`. Se você mover os arquivos, certifique-se de ajustar os caminhos.
*   **Depuração:** Em caso de problemas, verifique a saída do terminal onde você executou `app.py` para mensagens de erro. O `api_cliente.py` inclui `print` statements para ajudar na depuração de requisições.

Esperamos que este README seja útil e que você tenha uma ótima experiência com o nosso sistema! Se tiver alguma dúvida ou encontrar algum problema, não hesite em nos procurar.
