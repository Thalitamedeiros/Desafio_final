from datetime import timedelta

from django.contrib import admin
from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Cuidado, Especie, Planta, Usuario


class BaseHortaTests(APITestCase):
    def setUp(self):
        self.hoje = timezone.localdate()

        self.especie_samambaia = Especie.objects.create(
            nome_popular="Samambaia",
            nome_cientifico="Nephrolepis exaltata",
            luminosidade=Especie.Luminosidade.MEIA_SOMBRA,
            rega_recomendada_dias=3,
        )
        self.especie_manjericao = Especie.objects.create(
            nome_popular="Manjericão",
            nome_cientifico="Ocimum basilicum",
            luminosidade=Especie.Luminosidade.SOL_PLENO,
            rega_recomendada_dias=2,
        )
        self.maria = Usuario.objects.create(
            nome="Maria Silva", email="maria@exemplo.com", cidade="São Luís"
        )
        self.joao = Usuario.objects.create(
            nome="João Souza", email="joao@exemplo.com", cidade="Recife"
        )

        self.samambaia = Planta.objects.create(
            nome="Samambaia teste",
            especie=self.especie_samambaia,
            usuario=self.maria,
            canteiro="Varanda A",
            local=Planta.Local.INTERNO,
            quantidade=2,
            frequencia_rega_dias=3,
            precisa_sol=False,
            status=Planta.Status.CRESCENDO,
            data_plantio=self.hoje - timedelta(days=20),
            ultima_rega=self.hoje - timedelta(days=1),
        )
        self.manjericao = Planta.objects.create(
            nome="Manjericao",
            especie=self.especie_manjericao,
            usuario=self.joao,
            canteiro="Canteiro B",
            local=Planta.Local.EXTERNO,
            quantidade=4,
            frequencia_rega_dias=2,
            precisa_sol=True,
            status=Planta.Status.PRONTA_COLHEITA,
            data_plantio=self.hoje - timedelta(days=30),
            ultima_rega=self.hoje - timedelta(days=4),
        )

    def nomes(self, resposta):
        return [planta["nome"] for planta in resposta.data]


class PlantaCRUDTests(BaseHortaTests):
    def test_listar_plantas_retorna_200(self):
        resposta = self.client.get("/api/plantas/")

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta.data), 2)
        self.assertEqual(resposta.data[0]["nome"], "Manjericao")
        self.assertEqual(resposta.data[1]["nome"], "Samambaia teste")

    def test_criar_planta_com_especie_id_e_usuario_id_retorna_201(self):
        hortela = Especie.objects.create(
            nome_popular="Hortelã",
            nome_cientifico="Mentha spicata",
            luminosidade=Especie.Luminosidade.MEIA_SOMBRA,
            rega_recomendada_dias=1,
        )
        payload = {
            "nome": "Hortela",
            "especie_id": hortela.id,
            "usuario_id": self.maria.id,
            "canteiro": "Canteiro C",
            "local": Planta.Local.EXTERNO,
            "quantidade": 3,
            "frequencia_rega_dias": 2,
            "precisa_sol": True,
            "status": Planta.Status.GERMINANDO,
            "data_plantio": str(self.hoje - timedelta(days=5)),
        }

        resposta = self.client.post("/api/plantas/", payload, format="json")

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Planta.objects.count(), 3)
        self.assertEqual(resposta.data["nome"], "Hortela")
        self.assertEqual(resposta.data["especie_id"], hortela.id)
        self.assertEqual(resposta.data["especie"]["nome_popular"], "Hortelã")
        self.assertEqual(resposta.data["usuario"]["nome"], "Maria Silva")
        self.assertTrue(resposta.data["precisa_de_rega"])

    def test_criar_planta_com_especie_inexistente_retorna_400(self):
        payload = {
            "nome": "Hortela",
            "especie_id": 999,
            "canteiro": "Canteiro C",
            "data_plantio": str(self.hoje),
        }

        resposta = self.client.post("/api/plantas/", payload, format="json")

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("especie_id", resposta.data)

    def test_detalhar_planta_retorna_200(self):
        resposta = self.client.get(f"/api/plantas/{self.samambaia.id}/")

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["nome"], "Samambaia teste")
        self.assertEqual(resposta.data["canteiro"], "Varanda A")
        self.assertEqual(resposta.data["especie"]["nome_cientifico"], "Nephrolepis exaltata")

    def test_substituir_planta_com_put_retorna_200(self):
        payload = {
            "nome": "Samambaia americana",
            "especie_id": self.especie_samambaia.id,
            "usuario_id": self.joao.id,
            "canteiro": "Sala",
            "local": Planta.Local.INTERNO,
            "quantidade": 1,
            "frequencia_rega_dias": 4,
            "precisa_sol": False,
            "status": Planta.Status.CRESCENDO,
            "data_plantio": str(self.hoje - timedelta(days=20)),
            "ultima_rega": str(self.hoje),
        }

        resposta = self.client.put(
            f"/api/plantas/{self.samambaia.id}/",
            payload,
            format="json",
        )

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.samambaia.refresh_from_db()
        self.assertEqual(self.samambaia.nome, "Samambaia americana")
        self.assertEqual(self.samambaia.canteiro, "Sala")
        self.assertEqual(self.samambaia.frequencia_rega_dias, 4)
        self.assertEqual(self.samambaia.usuario, self.joao)

    def test_atualizar_parcialmente_planta_com_patch_retorna_200(self):
        resposta = self.client.patch(
            f"/api/plantas/{self.samambaia.id}/",
            {"quantidade": 5, "canteiro": "Estufa"},
            format="json",
        )

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.samambaia.refresh_from_db()
        self.assertEqual(self.samambaia.quantidade, 5)
        self.assertEqual(self.samambaia.canteiro, "Estufa")
        self.assertEqual(self.samambaia.especie, self.especie_samambaia)

    def test_remover_planta_com_delete_retorna_204(self):
        resposta = self.client.delete(f"/api/plantas/{self.manjericao.id}/")

        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Planta.objects.filter(id=self.manjericao.id).exists())


class FiltrosPlantaTests(BaseHortaTests):
    def test_filtra_por_local(self):
        resposta = self.client.get("/api/plantas/", {"local": "externo"})

        self.assertEqual(self.nomes(resposta), ["Manjericao"])

    def test_filtra_por_precisa_regar(self):
        resposta = self.client.get("/api/plantas/", {"precisa_regar": "true"})

        self.assertEqual(self.nomes(resposta), ["Manjericao"])

    def test_filtra_por_status(self):
        resposta = self.client.get("/api/plantas/", {"status": "crescendo"})

        self.assertEqual(self.nomes(resposta), ["Samambaia teste"])

    def test_filtra_por_especie(self):
        resposta = self.client.get("/api/plantas/", {"especie": self.especie_samambaia.id})

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(self.nomes(resposta), ["Samambaia teste"])

    def test_filtra_por_usuario(self):
        resposta = self.client.get("/api/plantas/", {"usuario": self.joao.id})

        self.assertEqual(self.nomes(resposta), ["Manjericao"])

    def test_filtros_podem_ser_combinados(self):
        resposta = self.client.get(
            "/api/plantas/", {"usuario": self.maria.id, "local": "externo"}
        )

        self.assertEqual(self.nomes(resposta), [])

    def test_filtro_de_especie_com_texto_retorna_400(self):
        resposta = self.client.get("/api/plantas/", {"especie": "samambaia"})

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("especie", resposta.data)

    def test_filtro_de_usuario_com_texto_retorna_400(self):
        resposta = self.client.get("/api/plantas/", {"usuario": "maria"})

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("usuario", resposta.data)


class RegarPlantaTests(BaseHortaTests):
    def url(self, planta):
        return f"/api/plantas/{planta.id}/regar/"

    def test_regar_registra_cuidado_do_tipo_rega_e_atualiza_ultima_rega(self):
        resposta = self.client.post(
            self.url(self.manjericao),
            {"quantidade_agua_ml": 300, "observacao": "Regada de manhã"},
            format="json",
        )

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        cuidado = Cuidado.objects.get()
        self.assertEqual(cuidado.planta, self.manjericao)
        self.assertEqual(cuidado.tipo, Cuidado.Tipo.REGA)
        self.assertEqual(cuidado.quantidade_agua_ml, 300)
        self.assertEqual(cuidado.observacao, "Regada de manhã")
        self.manjericao.refresh_from_db()
        self.assertEqual(self.manjericao.ultima_rega, self.hoje)
        self.assertEqual(resposta.data["cuidado"]["id"], cuidado.id)
        self.assertEqual(resposta.data["planta"]["ultima_rega"], str(self.hoje))
        self.assertFalse(resposta.data["planta"]["precisa_de_rega"])

    def test_regar_sem_corpo_tambem_registra_o_cuidado(self):
        resposta = self.client.post(self.url(self.samambaia))

        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        cuidado = Cuidado.objects.get()
        self.assertIsNone(cuidado.quantidade_agua_ml)
        self.assertEqual(cuidado.observacao, "")

    def test_regar_duas_vezes_no_mesmo_dia_retorna_409(self):
        self.client.post(self.url(self.manjericao))

        resposta = self.client.post(self.url(self.manjericao))

        self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(resposta.data["erro"], "Esta planta já foi regada hoje.")
        self.assertEqual(Cuidado.objects.count(), 1)

    def test_regar_planta_colhida_retorna_400(self):
        self.samambaia.status = Planta.Status.COLHIDA
        self.samambaia.save()

        resposta = self.client.post(self.url(self.samambaia))

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Cuidado.objects.exists())

    def test_regar_com_quantidade_de_agua_invalida_retorna_400_e_nao_registra(self):
        resposta = self.client.post(
            self.url(self.manjericao), {"quantidade_agua_ml": 0}, format="json"
        )

        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("quantidade_agua_ml", resposta.data)
        self.assertFalse(Cuidado.objects.exists())
        self.manjericao.refresh_from_db()
        self.assertEqual(self.manjericao.ultima_rega, self.hoje - timedelta(days=4))

    def test_regar_planta_inexistente_retorna_404(self):
        resposta = self.client.post("/api/plantas/999/regar/")

        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)


class HistoricoTests(BaseHortaTests):
    def setUp(self):
        super().setUp()
        agora = timezone.now()
        self.poda = Cuidado.objects.create(
            planta=self.samambaia,
            tipo=Cuidado.Tipo.PODA,
            data_hora=agora - timedelta(days=3),
        )
        self.rega = Cuidado.objects.create(
            planta=self.samambaia,
            tipo=Cuidado.Tipo.REGA,
            quantidade_agua_ml=200,
            data_hora=agora - timedelta(days=1),
        )
        Cuidado.objects.create(planta=self.manjericao, tipo=Cuidado.Tipo.ADUBACAO)

    def test_historico_traz_so_os_cuidados_da_planta_do_mais_recente_ao_mais_antigo(self):
        resposta = self.client.get(f"/api/plantas/{self.samambaia.id}/historico/")

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual([c["id"] for c in resposta.data], [self.rega.id, self.poda.id])
        self.assertEqual(resposta.data[0]["tipo_display"], "Rega")
        self.assertEqual(resposta.data[0]["planta_nome"], "Samambaia teste")

    def test_historico_filtra_por_tipo(self):
        resposta = self.client.get(
            f"/api/plantas/{self.samambaia.id}/historico/", {"tipo": "poda"}
        )

        self.assertEqual([c["id"] for c in resposta.data], [self.poda.id])

    def test_historico_de_planta_sem_cuidados_vem_vazio(self):
        planta = Planta.objects.create(
            nome="Alface", canteiro="C1", data_plantio=self.hoje
        )

        resposta = self.client.get(f"/api/plantas/{planta.id}/historico/")

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data, [])

    def test_historico_de_planta_inexistente_retorna_404(self):
        resposta = self.client.get("/api/plantas/999/historico/")

        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)


class ResumoTests(BaseHortaTests):
    def test_resumo_retorna_200_e_totais(self):
        resposta = self.client.get("/api/plantas/resumo/")

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(
            resposta.data,
            {
                "total": 2,
                "internas": 1,
                "externas": 1,
                "precisam_regar": 1,
                "regadas_hoje": 0,
                "por_especie": [
                    {
                        "especie_id": self.especie_manjericao.id,
                        "especie": "Manjericão",
                        "total": 1,
                    },
                    {
                        "especie_id": self.especie_samambaia.id,
                        "especie": "Samambaia",
                        "total": 1,
                    },
                ],
                "cuidados": {
                    "total": 0,
                    "por_tipo": {"rega": 0, "adubacao": 0, "poda": 0, "troca_vaso": 0},
                },
            },
        )

    def test_resumo_conta_regas_de_hoje_e_cuidados_por_tipo(self):
        self.client.post(f"/api/plantas/{self.manjericao.id}/regar/")
        Cuidado.objects.create(planta=self.samambaia, tipo=Cuidado.Tipo.PODA)

        resposta = self.client.get("/api/plantas/resumo/")

        self.assertEqual(resposta.data["precisam_regar"], 0)
        self.assertEqual(resposta.data["regadas_hoje"], 1)
        self.assertEqual(resposta.data["cuidados"]["total"], 2)
        self.assertEqual(resposta.data["cuidados"]["por_tipo"]["rega"], 1)
        self.assertEqual(resposta.data["cuidados"]["por_tipo"]["poda"], 1)


class AdminTests(TestCase):
    def setUp(self):
        especie = Especie.objects.create(
            nome_popular="Manjericão",
            nome_cientifico="Ocimum basilicum",
            luminosidade=Especie.Luminosidade.SOL_PLENO,
            rega_recomendada_dias=2,
        )
        usuario = Usuario.objects.create(
            nome="Maria Silva", email="maria@exemplo.com", cidade="São Luís"
        )
        planta = Planta.objects.create(
            nome="Manjericão da varanda",
            especie=especie,
            usuario=usuario,
            canteiro="A1",
            data_plantio=timezone.localdate(),
        )
        Cuidado.objects.create(planta=planta, tipo=Cuidado.Tipo.REGA, observacao="manhã")

        self.client.force_login(
            User.objects.create_superuser("admin", "admin@exemplo.com", "senha-teste")
        )

    def test_especie_usuario_e_cuidado_tem_lista_filtro_e_busca(self):
        for modelo in (Especie, Usuario, Cuidado):
            with self.subTest(modelo=modelo.__name__):
                configuracao = admin.site._registry[modelo]
                self.assertTrue(configuracao.list_display)
                self.assertTrue(configuracao.list_filter)
                self.assertTrue(configuracao.search_fields)

    def test_listas_do_admin_abrem_com_busca(self):
        for caminho in ("especie", "usuario", "planta", "cuidado"):
            with self.subTest(caminho=caminho):
                resposta = self.client.get(f"/admin/plantas/{caminho}/", {"q": "Man"})
                self.assertEqual(resposta.status_code, 200)
