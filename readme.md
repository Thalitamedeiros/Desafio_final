# Horta e Plantas (API REST)
 
**Tema:** Horta e Plantas · **Grupo 39** · Entrega 2
 
**Descrição do problema:** quem cuida de uma horta precisa saber o que foi plantado, onde está cada planta e quando regá-la.
Sem um registro, é fácil esquecer uma rega ou regar duas vezes no mesmo dia.
Esta API cadastra espécies, usuários, plantas e cuidados; filtra as plantas, registra as regas, mostra o histórico e resume a horta.
 
**Integrantes e contribuições** (conforme o histórico de commits):
 
| Integrante | GitHub | O que fez |
|---|---|---|
| Thalita Medeiros | [@Thalitamedeiros](https://github.com/Thalitamedeiros) | Criou o `requirements.txt`, o `.gitignore` e a estrutura inicial do projeto Django e do app `plantas` |
| Láyla Pimentel | [@laylapimentel](https://github.com/laylapimentel) | Criou o model `Planta` com as regras de rega, configurou o painel administrativo e o nome do app |
| Breno Gatinho | [@Bn-gj](https://github.com/Bn-gj) | Adicionou o campo `local`, renomeou `sol_pleno` para `precisa_sol`, criou a migração, o serializer com validações, o ViewSet, as rotas, os filtros, a ação `regar` e o `resumo` |
| Alan Ferreira da Silva | `alan.ferreira1123` (autor nos commits) | Escreveu os testes do CRUD, corrigiu a ação `regar` e o filtro `precisa_regar`, fixou as versões das dependências e adicionou os prints do Postman |
| Ana Clara Alves | [@anaclaraalves-source](https://github.com/anaclaraalves-source) | Documentação, testes de integração e evidências da Entrega 2 |
 
- [Instalação](#instalação)
- [Tabela de endpoints](#tabela-de-endpoints)
- [Modelo de dados](#modelo-de-dados)
- [Exemplos em JSON da Entrega 2](#exemplos-em-json-da-entrega-2)
  
## Instalação
 
### Pré-requisitos
 
- Python 3.12 ou superior (exigido pelo Django 6.1)
- Git
- Docker com Compose e MySQL 8.4
 
As dependências estão em `requirements.txt`: Django 6.1.3, Django REST Framework 3.18.3, `mysqlclient` e `python-dotenv`.
 
### Passo a passo
 
**1. Clone o repositório**
 
```bash
git clone https://github.com/Thalitamedeiros/Desafio_final.git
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
 
**4. Configure e inicie o MySQL**

No Linux ou macOS: `cp .env.example .env`. No Windows (PowerShell): `Copy-Item .env.example .env`. Edite as senhas em `.env` e execute:

```bash
docker compose up -d db
```

O arquivo `.env` é local e ignorado pelo Git. `DB_HOST=127.0.0.1` e `DB_PORT=3306` conectam o Django ao MySQL do Docker. Se a porta 3306 estiver ocupada, altere a porta publicada em `docker-compose.yml` e `DB_PORT` em `.env`.

**5. Aplique as migrations**
 
```bash
python manage.py migrate
```
 
**6. (Opcional) Crie um usuário para o painel administrativo**
 
```bash
python manage.py createsuperuser
```
 
**7. Inicie o servidor**
 
```bash
python manage.py runserver
```
 
A API fica disponível em `http://127.0.0.1:8000/api/` e o painel administrativo em `http://127.0.0.1:8000/admin/`.
 
> Para usar outra porta: `python manage.py runserver 8001`.
 
### Testes automatizados

```bash
python manage.py test plantas
```

O Django cria um banco de teste separado. O usuário MySQL precisa de permissão para criá-lo. Nesta entrega, **75 testes passaram** com MySQL 8.4 e Django 6.1.3; veja o [registro da execução](docs/evidencias/testes.txt) e o [print aberto no VSCodium](docs/prints/20-vscode-testes.png).

## Tabela de endpoints
 
URL base: `http://127.0.0.1:8000`. Não é necessário autenticação. Mantenha a barra `/` no final das URLs.
 
| Verbo | Rota | Descrição | Status de sucesso | Status de erro |
|---|---|---|---|---|
| `GET` | `/api/plantas/` | Lista as plantas, em ordem de nome | `200` | |
| `GET` | `/api/plantas/?local=externo` | Filtra por local (`interno` ou `externo`) | `200` | |
| `GET` | `/api/plantas/?precisa_regar=true` | Filtra por necessidade de rega (`true` ou `false`) | `200` | |
| `GET` | `/api/plantas/?status=crescendo&especie=1&usuario=1` | Filtra por status, espécie e usuário; aceita combinação com os filtros acima | `200` | `400` para ID não numérico |
| `POST` | `/api/plantas/` | Cadastra uma planta | `201` | `400` |
| `GET` | `/api/plantas/{id}/` | Detalha uma planta | `200` | `404` |
| `PUT` | `/api/plantas/{id}/` | Atualiza a planta (exige os campos obrigatórios) | `200` | `400`, `404` |
| `PATCH` | `/api/plantas/{id}/` | Atualiza somente os campos enviados | `200` | `400`, `404` |
| `DELETE` | `/api/plantas/{id}/` | Remove uma planta | `204` | `404` |
| `POST` | `/api/plantas/{id}/regar/` | Atualiza a última rega e registra um `Cuidado` | `201` | `400`, `404`, `409` |
| `GET` | `/api/plantas/{id}/historico/?tipo=rega` | Lista os cuidados da planta, com filtro opcional por tipo | `200` | `404` |
| `GET` | `/api/plantas/resumo/` | Mostra os totais da horta | `200` | |
| `GET/POST` | `/api/especies/`, `/api/usuarios/`, `/api/cuidados/` | Lista e cadastra registros | `200`, `201` | `400` |
| `GET/PUT/PATCH/DELETE` | `/api/especies/{id}/`, `/api/usuarios/{id}/`, `/api/cuidados/{id}/` | Consulta, altera e exclui registros | `200`, `204` | `400`, `404`; `409` ao excluir espécie ou usuário com plantas |
 
Um método não aceito pela rota retorna `405`. Os filtros podem ser combinados: `?local=externo&precisa_regar=true&status=crescendo`.
 
### Campos da planta
 
| Campo | Tipo | Obrigatório | Padrão | Regras |
|---|---|---|---|---|
| `id` | inteiro | | automático | Somente leitura |
| `nome` | texto | Sim | | Até 100 caracteres |
| `especie_id` | inteiro ou `null` | Não | `null` | ID de `Especie`; o objeto `especie` é somente leitura |
| `usuario_id` | inteiro ou `null` | Não | `null` | ID de `Usuario`; o objeto `usuario` é somente leitura |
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


## Modelo de dados

```mermaid
erDiagram
    ESPECIE |o--o{ PLANTA : "PROTECT"
    USUARIO |o--o{ PLANTA : "PROTECT"
    PLANTA ||--o{ CUIDADO : "CASCADE"
    ESPECIE {
        bigint id PK
        varchar nome_popular
        varchar nome_cientifico UK
        varchar luminosidade
        int rega_recomendada_dias
    }
    USUARIO {
        bigint id PK
        varchar nome
        varchar email UK
        varchar cidade
        date data_cadastro
    }
    PLANTA {
        bigint id PK
        bigint especie_id FK
        bigint usuario_id FK
        varchar nome
        varchar canteiro
        date data_plantio
        date ultima_rega
    }
    CUIDADO {
        bigint id PK
        bigint planta_id FK
        varchar tipo
        datetime data_hora
        varchar observacao
        int quantidade_agua_ml
    }
```

O diagrama mostra os campos principais. `Planta.especie` e `Planta.usuario` aceitam `null` para manter os cadastros da Entrega 1. As relações reversas são `especie.plantas`, `usuario.plantas` e `planta.cuidados`.

| Relação | `on_delete` | Comportamento |
|---|---|---|
| Planta → Especie | `PROTECT` | Impede excluir a espécie enquanto houver plantas associadas; a API retorna `409`. |
| Planta → Usuario | `PROTECT` | Impede excluir o usuário enquanto houver plantas associadas; a API retorna `409`. |
| Cuidado → Planta | `CASCADE` | Exclui os cuidados junto com a planta. |

Os quatro models possuem `__str__` e `Meta.ordering`. [Tabelas no DBeaver](docs/prints/18-dbeaver-tabelas.png) · [Relacionamentos no DBeaver](docs/prints/19-dbeaver-relacoes.png).

## Exemplos em JSON da Entrega 2

Os IDs e horários são ilustrativos. Envie `Content-Type: application/json` nas requisições com corpo.

### Espécie e usuário

`POST /api/especies/`:

```json
{"nome_popular":"Manjericão","nome_cientifico":"Ocimum basilicum","luminosidade":"sol_pleno","rega_recomendada_dias":2}
```

`POST /api/usuarios/`:

```json
{"nome":"Ana Silva","email":"ana@example.com","cidade":"Belém"}
```

As duas rotas retornam `201` com o ID do novo registro. `nome_cientifico` e `email` são únicos.

### Planta com relacionamentos

`POST /api/plantas/`:

```json
{"nome":"Manjericão da varanda","especie_id":1,"usuario_id":1,"canteiro":"A1","local":"externo","data_plantio":"2026-12-01"}
```

A resposta `201` inclui `especie_id`, `usuario_id`, os objetos completos `especie` e `usuario`, e os demais campos da planta. Para atualizar os relacionamentos, envie os IDs. IDs inexistentes retornam `400`.

### Rega, histórico e resumo

`POST /api/plantas/1/regar/` aceita corpo opcional:

```json
{"quantidade_agua_ml":300,"observacao":"Regada pela manhã"}
```

A resposta `201` contém `planta` com `ultima_rega` atualizada e `cuidado` com o registro do tipo `rega`. Uma segunda rega no mesmo dia retorna `409` com `{"erro":"Esta planta já foi regada hoje."}`. Esse conflito é separado do `409` para excluir uma espécie ou usuário com plantas.

`GET /api/plantas/1/historico/` lista os cuidados do mais recente ao mais antigo. `?tipo=rega` mostra somente regas. Um item da lista:

```json
{"id":1,"planta":1,"planta_nome":"Manjericão da varanda","tipo":"rega","tipo_display":"Rega","data_hora":"2026-12-12T10:00:00-03:00","observacao":"Regada pela manhã","quantidade_agua_ml":300}
```

`GET /api/plantas/resumo/`:

```json
{"total":1,"internas":0,"externas":1,"precisam_regar":0,"regadas_hoje":1,"por_especie":[{"especie_id":1,"especie":"Manjericão","total":1}],"cuidados":{"total":1,"por_tipo":{"rega":1,"adubacao":0,"poda":0,"troca_vaso":0}}}
```

Os totais contam cadastros, não a soma do campo `quantidade`.

## Exemplos em JSON da Entrega 1 (histórico)
 
Os exemplos abaixo foram preservados da documentação anterior para acompanhar os prints do Postman. Eles usam o formato antigo de `especie` como texto e a resposta antiga da rota de rega (`200`). Para a API atual, use os exemplos da Entrega 2 acima. Datas, horários e IDs abaixo são ilustrativos.
 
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
 
Estes testes manuais foram feitos na Entrega 1, no Postman, com o servidor na porta `8001`. Alguns corpos e respostas mudaram na Entrega 2. Os [75 testes automatizados atuais](docs/evidencias/testes.txt) cobrem models, relacionamentos, serializers, endpoints, CRUD, exclusões permitidas, conflitos `409`, rega, histórico, resumo e Admin.
 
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
 
