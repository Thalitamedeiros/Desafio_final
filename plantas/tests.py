from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Planta


class PlantaCRUDTests(APITestCase):
    def setUp(self):
        self.hoje = timezone.localdate()
        self.samambaia = Planta.objects.create(
            nome="Samambaia teste",
            especie="Nephrolepis exaltata",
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
            especie="Ocimum basilicum",
            canteiro="Canteiro B",
            local=Planta.Local.EXTERNO,
            quantidade=4,
            frequencia_rega_dias=2,
            precisa_sol=True,
            status=Planta.Status.PRONTA_COLHEITA,
            data_plantio=self.hoje - timedelta(days=30),
            ultima_rega=self.hoje - timedelta(days=4),
        )

    def test_listar_plantas_retorna_200(self):
        resposta = self.client.get("/api/plantas/")

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(len(resposta.data), 2)
        self.assertEqual(resposta.data[0]["nome"], "Manjericao")
        self.assertEqual(resposta.data[1]["nome"], "Samambaia teste")

    def test_criar_planta_retorna_201(self):
        payload = {
            "nome": "Hortela",
            "especie": "Mentha spicata",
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
        self.assertTrue(resposta.data["precisa_de_rega"])

    def test_detalhar_planta_retorna_200(self):
        resposta = self.client.get(f"/api/plantas/{self.samambaia.id}/")

        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["nome"], "Samambaia teste")
        self.assertEqual(resposta.data["canteiro"], "Varanda A")

    def test_substituir_planta_com_put_retorna_200(self):
        payload = {
            "nome": "Samambaia americana",
            "especie": "Nephrolepis exaltata",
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

    def test_remover_planta_com_delete_retorna_204(self):
        resposta = self.client.delete(f"/api/plantas/{self.manjericao.id}/")

        self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Planta.objects.filter(id=self.manjericao.id).exists())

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
            },
        )
