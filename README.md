# IT.PRO.TUTORIALS

Plataforma Flask para consulta e organização de tutoriais em vídeo sobre tecnologia e infraestrutura de TI.

## Regras de acesso

- Visitantes, bolsistas, estagiários e alunos podem acessar a página inicial, navegar pelas categorias, pesquisar e assistir aos vídeos sem criar conta.
- Quem deseja cadastrar, editar ou excluir tutoriais precisa criar uma conta de colaborador e entrar no sistema.
- As senhas são armazenadas com hash seguro; a senha original nunca é gravada no banco.
- As rotas de alteração exigem sessão autenticada e a exclusão usa POST com proteção CSRF.

## Requisitos

- Python 3.10 ou superior
- MySQL 8 (ou versão compatível)
- pip

## Instalação no Windows

1. Abra o terminal na pasta do projeto.
2. Crie e ative um ambiente virtual:

   ```powershell
   python -m venv venvpython -m venv venv
   .\venv\Scripts\activate
   ```

3. Instale as dependências:

   ```powershell
   pip install -r requirements.txt
   ```

4. Configure o MySQL. Por padrão, o projeto usa banco `tcc_luzia_guilherme`, usuário `root`, senha `labinfo` e host `localhost`. Se seu MySQL tiver outras configurações, defina as variáveis de ambiente `DB_NAME`, `DB_USERNAME`, `DB_PASSWORD`, `DB_HOST` e `DB_PORT`.
5. Defina uma chave secreta própria antes de publicar o sistema:

   ```powershell
   $env:SECRET_KEY = "coloque-uma-chave-longa-e-aleatoria-aqui"
   ```

6. Crie o banco e as tabelas:

   ```powershell
   python criar_banco.py
   ```

7. Inicie a aplicação:

   ```powershell
   python run.py
   ```

8. Acesse `http://127.0.0.1:5000`.

## Como usar

- Para assistir e pesquisar vídeos, basta abrir a página inicial.
- Para contribuir, clique em **Quero colaborar**, crie uma conta e faça login.
- Depois de entrar, o botão **Novo vídeo** fica disponível. Usuários autenticados também podem editar e excluir tutoriais.

## Observação sobre banco de dados existente

`db.create_all()` cria tabelas que ainda não existem, como a nova tabela `usuarios`, e preserva os registros já existentes. Ele não altera automaticamente colunas de tabelas antigas. Se futuramente houver mudança na estrutura da tabela `tutoriais`, use uma migração com Flask-Migrate.

## Segurança antes de publicar

- Troque `SECRET_KEY` por uma chave aleatória e mantenha-a fora do GitHub.
- Configure as credenciais reais do MySQL por variáveis de ambiente.
- Use HTTPS em produção e ajuste `SESSION_COOKIE_SECURE`/Talisman para o servidor de produção.
- O cadastro de colaborador está aberto: qualquer pessoa que criar uma conta poderá cadastrar, editar e excluir tutoriais. Se a plataforma precisar aceitar somente colaboradores previamente autorizados, será necessário adicionar aprovação de contas ou convite.
