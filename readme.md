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

## Tabela de endpoints
 
URL base: `http://127.0.0.1:8000`. Não é necessário autenticação. Mantenha a barra `/` no final das URLs.
 
| Verbo | Rota | Descrição | Status de sucesso | Status de erro |
|---|---|---|---|---|
| `GET` | `/api/plantas/` | Lista as plantas, em ordem de nome | `200` | |
| `GET` | `/api/plantas/?local=externo` | Filtra por local (`interno` ou `externo`) | `200` | |
| `GET` | `/api/plantas/?precisa_regar=true` | Filtra por necessidade de rega (`true` ou `false`) | `200` | |
| `POST` | `/api/plantas/` | Cadastra uma planta | `201` | `400` |
| `GET` | `/api/plantas/{id}/` | Detalha uma planta | `200` | `404` |
| `PUT` | `/api/plantas/{id}/` | Atualiza a planta (exige os campos obrigatórios) | `200` | `400`, `404` |
| `PATCH` | `/api/plantas/{id}/` | Atualiza somente os campos enviados | `200` | `400`, `404` |
| `DELETE` | `/api/plantas/{id}/` | Remove uma planta | `204` | `404` |
| `POST` | `/api/plantas/{id}/regar/` | Registra a rega com a data de hoje | `200` | `400`, `404`, `409` |
| `GET` | `/api/plantas/resumo/` | Mostra os totais da horta | `200` | |
 
Um método não aceito pela rota retorna `405`. Os dois filtros podem ser combinados: `?local=externo&precisa_regar=true`.
 
### Campos da planta
 
| Campo | Tipo | Obrigatório | Padrão | Regras |
|---|---|---|---|---|
| `id` | inteiro | | automático | Somente leitura |
| `nome` | texto | Sim | | Até 100 caracteres |
| `especie` | texto | Sim | | Até 100 caracteres |
| `canteiro` | texto | Sim | | Até 50 caracteres |
| `local` | texto | Não | `interno` | `interno` ou `externo` |
| `quantidade` | inteiro | Não | `1` | Mínimo 1 |
| `frequencia_rega_dias` | inteiro | Não | `2` | De 1 a 60 |
| `precisa_sol` | booleano | Não | `true` | |
| `status` | texto | Não | `germinando` | `germinando`, `crescendo`, `pronta_colheita`, `colhida` ou `morta` |
| `data_plantio` | data | Sim | | Formato `AAAA-MM-DD` |
| `ultima_rega` | data ou `null` | Não | `null` | Não pode estar no futuro |
| `precisa_de_rega` | booleano | | calculado | Somente leitura |
| `criado_em` | data e hora | | automático | Somente leitura |
| `atualizado_em` | data e hora | | automático | Somente leitura |
 
### Regras de rega
 
- Plantas `colhida` ou `morta` nunca precisam de rega e não podem ser regadas (`400`).
- Uma planta ativa que nunca foi regada precisa de rega.
- Nos demais casos, precisa de rega quando `ultima_rega + frequencia_rega_dias` é hoje ou uma data passada.
- Cada planta só pode ser regada pela rota `/regar/` uma vez por dia (`409`).
- A data de "hoje" segue o fuso `America/Sao_Paulo`.
 
---
```
 
> A configuração atual (`DEBUG = True` e `SECRET_KEY` no código) é apenas para desenvolvimento. Não use em produção.
 
---
 
