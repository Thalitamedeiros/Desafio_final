## Instalação
 
### Pré-requisitos
 
- Python 3.12 ou superior (exigido pelo Django 6.1)
- Git
 
As dependências estão em `requirements.txt`: `Django==6.1.3` e `djangorestframework==3.18.3`.
 
### Passo a passo
 
**1. Clone o repositório**
 
```bash
git clone https://github.com/anaclaraalves-source/Desafio_final.git
cd Desafio_final
```
 
**2. Crie e ative o ambiente virtual**
 
Linux ou macOS:
 
```bash
python3 -m venv venv
source venv/bin/activate
```
 
Windows (PowerShell):
 
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```
 
**3. Instale as dependências**
 
```bash
pip install -r requirements.txt
```
 
**4. Crie o banco de dados**
 
```bash
python manage.py migrate
```
 
**5. (Opcional) Crie um usuário para o painel administrativo**
 
```bash
python manage.py createsuperuser
```
 
**6. Inicie o servidor**
 
```bash
python manage.py runserver
```
 
A API fica disponível em `http://127.0.0.1:8000/api/` e o painel administrativo em `http://127.0.0.1:8000/admin/`.
 
> Para usar outra porta: `python manage.py runserver 8001`.
 
### Testes automatizados
 
```bash
python manage.py test plantas
```
 
> A configuração atual (`DEBUG = True` e `SECRET_KEY` no código) é apenas para desenvolvimento. Não use em produção.
 
---
 
