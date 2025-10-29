# Deploy no Linode com Apache

Este guia resume os passos pra colocar o projeto **cemidash.com.br** em produção no servidor Linode (`172.235.142.142`) que já usa Apache para outros domínios.

> Os caminhos abaixo assumem que o código ficará em `/var/www/cemidash`. Ajuste conforme necessário.

## 1. Preparar o servidor

```bash
sudo apt update
sudo apt install -y python3-pip python3-venv libapache2-mod-wsgi-py3 git
```

Se o Apache ainda não estiver habilitado:

```bash
sudo systemctl enable apache2
sudo systemctl start apache2
```

## 2. Obter o código

```bash
sudo mkdir -p /var/www/cemidash
sudo chown $USER:www-data /var/www/cemidash
cd /var/www/cemidash
git clone <repo-url> .  # ou copie os arquivos do projeto
```

## 3. Configurar ambiente Python

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r leitor-planilhas-uniceplac/requirements.txt
```

Crie o arquivo `.env` na raiz (`/var/www/cemidash/.env`) usando `.env.example` como base e ajuste:

```bash
cp leitor-planilhas-uniceplac/.env.example .env
nano .env
```

> Defina uma `DJANGO_SECRET_KEY` forte e configure `DATABASE_URL`. Para continuar com SQLite, use `sqlite:////var/www/cemidash/db.sqlite3`. Para PostgreSQL, defina `postgres://user:senha@host:5432/banco` e garanta que o pacote `libpq-dev` esteja instalado.

## 4. Aplicar migrações e coletar estáticos

```bash
cd leitor-planilhas-uniceplac
source ../venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
```

Garanta que Apache tenha permissão de leitura no diretório do projeto e de escrita em `db.sqlite3`, `media/` e `staticfiles/` (se for manter SQLite).

```bash
sudo chown -R www-data:www-data /var/www/cemidash/staticfiles /var/www/cemidash/media
# Caso use SQLite:
sudo chown www-data:www-data /var/www/cemidash/db.sqlite3
```

## 5. Configuração do Apache

1. Copie o arquivo `deploy/apache/cemidash.wsgi` para `/var/www/cemidash/cemidash.wsgi`.
2. Ajuste o arquivo se o diretório do projeto for diferente.
3. Copie `deploy/apache/cemidash.conf` para `/etc/apache2/sites-available/cemidash.conf` e revise os caminhos, `ServerName` e `ServerAlias` conforme necessário.

```bash
sudo cp deploy/apache/cemidash.conf /etc/apache2/sites-available/cemidash.conf
sudo a2ensite cemidash.conf
sudo a2dissite 000-default.conf   # se não for mais necessário
sudo systemctl reload apache2
```

### HTTPS

Instale e configure o certbot quando o domínio já estiver apontando pro servidor:

```bash
sudo apt install -y certbot python3-certbot-apache
sudo certbot --apache -d cemidash.com.br -d www.cemidash.com.br
```

Depois de ativar HTTPS, atualize a `.env` para definir `DJANGO_HSTS_SECONDS` (ex.: `31536000`) e reloaded Apache.

## 6. Pós-deploy

- Teste `python manage.py check --deploy`.
- Configure um cron/supervisor caso precise de tarefas agendadas.
- Automatize backups do banco de dados (principalmente se continuar com SQLite).

## 7. Atualizações futuras

```bash
cd /var/www/cemidash
source venv/bin/activate
git pull
pip install -r leitor-planilhas-uniceplac/requirements.txt
python leitor-planilhas-uniceplac/manage.py migrate
python leitor-planilhas-uniceplac/manage.py collectstatic --noinput
sudo systemctl reload apache2
```
