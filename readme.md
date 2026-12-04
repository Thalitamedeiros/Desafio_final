# Horta e Plantas (API REST)
 
**Tema:** Horta e Plantas · **Grupo 39** · Entrega 1
 
**Descrição do problema:** quem cuida de uma horta precisa saber o que foi plantado, onde está cada planta e quando regá-la.
Sem um registro, é fácil esquecer uma rega ou regar duas vezes no mesmo dia.
Esta API cadastra as plantas, filtra por local e necessidade de rega, registra as regas e resume a horta.
 
**Integrantes e contribuições** (conforme o histórico de commits):
 
| Integrante | GitHub | O que fez |
|---|---|---|
| Thalita Medeiros | [@Thalitamedeiros](https://github.com/Thalitamedeiros) | Criou o `requirements.txt`, o `.gitignore` e a estrutura inicial do projeto Django e do app `plantas` |
| Láyla Pimentel | [@laylapimentel](https://github.com/laylapimentel) | Criou o model `Planta` com as regras de rega, configurou o painel administrativo e o nome do app |
| Breno Gatinho | [@Bn-gj](https://github.com/Bn-gj) | Adicionou o campo `local`, renomeou `sol_pleno` para `precisa_sol`, criou a migração, o serializer com validações, o ViewSet, as rotas, os filtros, a ação `regar` e o `resumo` |
| Alan Ferreira da Silva | `alan.ferreira1123` (autor nos commits) | Escreveu os testes do CRUD, corrigiu a ação `regar` e o filtro `precisa_regar`, fixou as versões das dependências e adicionou os prints do Postman |
| Ana Clara Alves | [@anaclaraalves-source](https://github.com/anaclaraalves-source) | Documentação: instruções de instalação no README |
 
- [Instalação](#instalação)
- [Tabela de endpoints](#tabela-de-endpoints)
- [Exemplos em JSON](#exemplos-em-json)
  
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
 
> A configuração atual (`DEBUG = True` e `SECRET_KEY` no código) é apenas para desenvolvimento. Não use em produção.
 
---


## Exemplos em JSON
 
Envie o cabeçalho `Content-Type: application/json` nas requisições com corpo. Datas, horários e IDs abaixo são ilustrativos.
 
### Cadastrar planta (POST)
 
`POST /api/plantas/`
 
Requisição:
 
```json
{
  "nome": "Manjericao",
  "especie": "Ocimum basilicum",
  "canteiro": "Canteiro B",
  "local": "externo",
  "quantidade": 4,
  "frequencia_rega_dias": 2,
  "precisa_sol": true,
  "status": "crescendo",
  "data_plantio": "2026-11-20",
  "ultima_rega": "2026-11-30"
}
```
 
Resposta `201 Created`:
 
```json
{
  "id": 1,
  "nome": "Manjericao",
  "especie": "Ocimum basilicum",
  "canteiro": "Canteiro B",
  "local": "externo",
  "quantidade": 4,
  "frequencia_rega_dias": 2,
  "precisa_sol": true,
  "status": "crescendo",
  "data_plantio": "2026-11-20",
  "ultima_rega": "2026-11-30",
  "precisa_de_rega": true,
  "criado_em": "2026-12-03T20:56:07.815476-03:00",
  "atualizado_em": "2026-12-03T20:56:07.815500-03:00"
}
```
 
Exemplo com `curl` (Linux ou macOS), informando só os campos obrigatórios:
 
```bash
curl -X POST http://127.0.0.1:8000/api/plantas/ \
  -H "Content-Type: application/json" \
  -d '{"nome": "Hortela", "especie": "Mentha spicata", "canteiro": "Canteiro C", "data_plantio": "2026-11-20"}'
```
 
### Listar plantas (GET)
 
`GET /api/plantas/` (sem corpo)
 
Resposta `200 OK` (uma lista, sem paginação):
 
```json
[
  {
    "id": 1,
    "nome": "Manjericao",
    "especie": "Ocimum basilicum",
    "canteiro": "Canteiro B",
    "local": "externo",
    "quantidade": 4,
    "frequencia_rega_dias": 2,
    "precisa_sol": true,
    "status": "crescendo",
    "data_plantio": "2026-11-20",
    "ultima_rega": "2026-11-30",
    "precisa_de_rega": true,
    "criado_em": "2026-12-03T20:56:07.815476-03:00",
    "atualizado_em": "2026-12-03T20:56:07.815500-03:00"
  }
]
```
 
### Detalhar planta (GET)
 
`GET /api/plantas/1/` (sem corpo)
 
Resposta `200 OK`:
 
```json
{
  "id": 1,
  "nome": "Manjericao",
  "especie": "Ocimum basilicum",
  "canteiro": "Canteiro B",
  "local": "externo",
  "quantidade": 4,
  "frequencia_rega_dias": 2,
  "precisa_sol": true,
  "status": "crescendo",
  "data_plantio": "2026-11-20",
  "ultima_rega": "2026-11-30",
  "precisa_de_rega": true,
  "criado_em": "2026-12-03T20:56:07.815476-03:00",
  "atualizado_em": "2026-12-03T20:56:07.815511-03:00"
}
```
 
### Atualizar a planta (PUT)
 
`PUT /api/plantas/1/`
 
Requisição:
 
```json
{
  "nome": "Manjericao roxo",
  "especie": "Ocimum basilicum",
  "canteiro": "Canteiro C",
  "local": "externo",
  "quantidade": 6,
  "frequencia_rega_dias": 2,
  "precisa_sol": true,
  "status": "crescendo",
  "data_plantio": "2026-11-20",
  "ultima_rega": "2026-11-30"
}
```
 
Resposta `200 OK`:
 
```json
{
  "id": 1,
  "nome": "Manjericao roxo",
  "especie": "Ocimum basilicum",
  "canteiro": "Canteiro C",
  "local": "externo",
  "quantidade": 6,
  "frequencia_rega_dias": 2,
  "precisa_sol": true,
  "status": "crescendo",
  "data_plantio": "2026-11-20",
  "ultima_rega": "2026-11-30",
  "precisa_de_rega": true,
  "criado_em": "2026-12-03T20:56:07.815476-03:00",
  "atualizado_em": "2026-12-03T21:01:47.487539-03:00"
}
```
 
### Atualizar um campo (PATCH)
 
`PATCH /api/plantas/1/`
 
Requisição:
 
```json
{
  "quantidade": 8
}
```
 
Resposta `200 OK`:
 
```json
{
  "id": 1,
  "nome": "Manjericao roxo",
  "especie": "Ocimum basilicum",
  "canteiro": "Canteiro C",
  "local": "externo",
  "quantidade": 8,
  "frequencia_rega_dias": 2,
  "precisa_sol": true,
  "status": "crescendo",
  "data_plantio": "2026-11-20",
  "ultima_rega": "2026-11-30",
  "precisa_de_rega": true,
  "criado_em": "2026-12-03T20:56:07.815476-03:00",
  "atualizado_em": "2026-12-03T21:03:50.934620-03:00"
}
```
 
### Regar planta
 
`POST /api/plantas/1/regar/` (sem corpo)
 
Resposta `200 OK`:
 
```json
{
  "id": 1,
  "nome": "Manjericao roxo",
  "especie": "Ocimum basilicum",
  "canteiro": "Canteiro C",
  "local": "externo",
  "quantidade": 8,
  "frequencia_rega_dias": 2,
  "precisa_sol": true,
  "status": "crescendo",
  "data_plantio": "2026-11-20",
  "ultima_rega": "2026-12-03",
  "precisa_de_rega": false,
  "criado_em": "2026-12-03T20:56:07.815476-03:00",
  "atualizado_em": "2026-12-03T21:07:03.819124-03:00"
}
```
 
### Resumo da horta
 
`GET /api/plantas/resumo/`
 
Resposta `200 OK`:
 
```json
{
  "total": 2,
  "internas": 1,
  "externas": 1,
  "precisam_regar": 1
}
```
 
Os totais contam cadastros, e não a soma do campo `quantidade`.
 
### Remover planta (DELETE)
 
`DELETE /api/plantas/1/` (sem corpo)
 
Resposta `204 No Content`, sem corpo.
 
### Erros
 
**`400 Bad Request`: frequência de rega fora do intervalo** (por exemplo, `61`)
 
```json
{
  "frequencia_rega_dias": [
    "A frequência de rega deve ser entre 1 e 60 dias."
  ]
}
```
 
**`400 Bad Request`: última rega no futuro**
 
```json
{
  "ultima_rega": [
    "A data da última rega não pode estar no futuro."
  ]
}
```
 
**`400 Bad Request`: regar planta colhida ou morta**
 
```json
{
  "erro": "Não é possível regar uma planta colhida ou morta."
}
```
 
**`409 Conflict`: planta já regada hoje**
 
```json
{
  "erro": "Esta planta já foi regada hoje."
}
```
 
**`404 Not Found`: ID inexistente**
 
```json
{
  "detail": "No Planta matches the given query."
}
```
 
**`405 Method Not Allowed`: por exemplo, `DELETE /api/plantas/`**
 
```json
{
  "detail": "Método \"DELETE\" não é permitido."
}
```
 
### Prints dos testes (Postman)
 
Os testes manuais foram feitos no Postman, com o servidor na porta `8001`.
 
| Teste | Status | Print |
|---|---|---|
| Criar planta | 201 | [ver print](docs/prints/01-post-criar-planta-201.png) |
| Criar babosa | 201 | [ver print](docs/prints/02-post-criar-babosa-201.png) |
| Listar plantas | 200 | [ver print](docs/prints/03-get-listar-plantas-200.png) |
| Detalhar planta | 200 | [ver print](docs/prints/04-get-detalhar-planta-200.png) |
| Substituir planta (PUT) | 200 | [ver print](docs/prints/05-put-substituir-planta-200.png) |
| Alterar quantidade (PATCH) | 200 | [ver print](docs/prints/06-patch-alterar-quantidade-200.png) |
| Filtrar por local | 200 | [ver print](docs/prints/07-get-filtro-local-200.png) |
| Filtrar quem precisa de rega | 200 | [ver print](docs/prints/08-get-filtro-precisa-regar-200.png) |
| Resumo | 200 | [ver print](docs/prints/09-get-resumo-200.png) |
| Regar | 200 | [ver print](docs/prints/10-post-regar-200.png) |
| Regar de novo no mesmo dia | 409 | [ver print](docs/prints/11-post-regar-de-novo-409.png) |
| Regar planta colhida | 400 | [ver print](docs/prints/12-post-regar-planta-colhida-400.png) |
| Enviar dado inválido | 400 | [ver print](docs/prints/13-post-dado-invalido-400.png) |
| Buscar ID inexistente | 404 | [ver print](docs/prints/14-get-id-inexistente-404.png) |
| DELETE na lista | 405 | [ver print](docs/prints/15-delete-na-lista-405.png) |
| Remover planta | 204 | [ver print](docs/prints/16-delete-remover-planta-204.png) |
| Coleção no Postman |  | [ver print](docs/prints/17-colecao-postman.png) |
 
