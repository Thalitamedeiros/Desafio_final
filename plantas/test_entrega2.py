"""Testes de integração das relações e dos endpoints da Entrega 2."""

from datetime import timedelta

from django.db.models import ProtectedError
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Cuidado, Especie, Planta, Usuario


class RelacionamentosTests(APITestCase):
    def setUp(self):
        self.especie = Especie.objects.create(
            nome_popular="Manjericão",
            nome_cientifico="Ocimum basilicum",
            luminosidade=Especie.Luminosidade.SOL_PLENO,
            rega_recomendada_dias=2,
        )
        self.usuario = Usuario.objects.create(
            nome="Ana Silva", email="ana@example.com", cidade="Belém"
        )
        self.planta = Planta.objects.create(
            nome="Manjericão da varanda",
            especie=self.especie,
            usuario=self.usuario,
            canteiro="A1",
            data_plantio=timezone.localdate() - timedelta(days=7),
        )
        self.cuidado = Cuidado.objects.create(
            planta=self.planta, tipo=Cuidado.Tipo.PODA
        )

    def test_chaves_estrangeiras_e_relacoes_reversas(self):
        self.assertEqual(list(self.especie.plantas.all()), [self.planta])
        self.assertEqual(list(self.usuario.plantas.all()), [self.planta])
        self.assertEqual(list(self.planta.cuidados.all()), [self.cuidado])
        self.assertEqual(self.planta.especie, self.especie)
        self.assertEqual(self.planta.usuario, self.usuario)
        self.assertEqual(self.cuidado.planta, self.planta)

    def test_models_tem_ordenacao_e_representacao(self):
        for modelo in (Especie, Usuario, Planta, Cuidado):
            with self.subTest(modelo=modelo.__name__):
                self.assertTrue(modelo._meta.ordering)
        self.assertIn("Manjericão", str(self.especie))
        self.assertIn("Ana", str(self.usuario))
        self.assertIn("Manjericão", str(self.planta))
        self.assertIn("Poda", str(self.cuidado))

    def test_especie_e_usuario_com_plantas_sao_protegidos_no_model(self):
        with self.assertRaises(ProtectedError):
            self.especie.delete()
        with self.assertRaises(ProtectedError):
            self.usuario.delete()
        self.assertTrue(Planta.objects.filter(pk=self.planta.pk).exists())

    def test_excluir_planta_apaga_cuidados_em_cascata(self):
        self.planta.delete()
        self.assertFalse(Cuidado.objects.filter(pk=self.cuidado.pk).exists())
        self.assertTrue(Especie.objects.filter(pk=self.especie.pk).exists())
        self.assertTrue(Usuario.objects.filter(pk=self.usuario.pk).exists())

    def test_exclusao_protegida_retorna_409_com_mensagem(self):
        for rota, objeto in (("especies", self.especie), ("usuarios", self.usuario)):
            with self.subTest(rota=rota):
                resposta = self.client.delete(f"/api/{rota}/{objeto.pk}/")
                self.assertEqual(resposta.status_code, status.HTTP_409_CONFLICT)
                self.assertIn("erro", resposta.data)
                self.assertTrue(type(objeto).objects.filter(pk=objeto.pk).exists())

    def test_exclusao_liberada_retorna_204(self):
        outra_especie = Especie.objects.create(
            nome_popular="Hortelã",
            nome_cientifico="Mentha spicata",
            luminosidade=Especie.Luminosidade.MEIA_SOMBRA,
            rega_recomendada_dias=1,
        )
        outro_usuario = Usuario.objects.create(
            nome="João Silva", email="joao@example.com", cidade="Recife"
        )
        for rota, objeto in (("especies", outra_especie), ("usuarios", outro_usuario)):
            with self.subTest(rota=rota):
                resposta = self.client.delete(f"/api/{rota}/{objeto.pk}/")
                self.assertEqual(resposta.status_code, status.HTTP_204_NO_CONTENT)
                self.assertFalse(type(objeto).objects.filter(pk=objeto.pk).exists())

    def test_conflitos_de_exclusao_e_rega_sao_distintos(self):
        exclusao = self.client.delete(f"/api/especies/{self.especie.pk}/")
        primeira_rega = self.client.post(f"/api/plantas/{self.planta.pk}/regar/")
        segunda_rega = self.client.post(f"/api/plantas/{self.planta.pk}/regar/")
        self.assertEqual(exclusao.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(primeira_rega.status_code, status.HTTP_201_CREATED)
        self.assertEqual(segunda_rega.status_code, status.HTTP_409_CONFLICT)
        self.assertNotEqual(exclusao.data["erro"], segunda_rega.data["erro"])
        self.assertEqual(Cuidado.objects.filter(planta=self.planta, tipo="rega").count(), 1)

    def test_crud_especies(self):
        rota = "/api/especies/"
        dados = {
            "nome_popular": "Hortelã",
            "nome_cientifico": "Mentha spicata",
            "luminosidade": "meia_sombra",
            "rega_recomendada_dias": 2,
        }
        criado = self.client.post(rota, dados, format="json")
        self.assertEqual(criado.status_code, status.HTTP_201_CREATED)
        detalhe = f"{rota}{criado.data['id']}/"
        self.assertEqual(self.client.get(detalhe).data["nome_popular"], "Hortelã")
        self.assertEqual(self.client.get(rota).status_code, status.HTTP_200_OK)
        substituido = self.client.put(
            detalhe, {**dados, "nome_popular": "Hortelã verde"}, format="json"
        )
        self.assertEqual(substituido.status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get(detalhe).data["nome_popular"], "Hortelã verde")
        atualizado = self.client.patch(detalhe, {"rega_recomendada_dias": 3}, format="json")
        self.assertEqual(atualizado.status_code, status.HTTP_200_OK)
        self.assertEqual(atualizado.data["rega_recomendada_dias"], 3)
        self.assertEqual(self.client.delete(detalhe).status_code, status.HTTP_204_NO_CONTENT)

    def test_crud_usuarios(self):
        rota = "/api/usuarios/"
        criado = self.client.post(
            rota,
            {"nome": "João Silva", "email": "joao@example.com", "cidade": "Recife"},
            format="json",
        )
        self.assertEqual(criado.status_code, status.HTTP_201_CREATED)
        detalhe = f"{rota}{criado.data['id']}/"
        self.assertEqual(self.client.get(detalhe).data["cidade"], "Recife")
        self.assertEqual(self.client.get(rota).status_code, status.HTTP_200_OK)
        substituido = self.client.put(
            detalhe,
            {"nome": "João Silva", "email": "joao@example.com", "cidade": "Olinda"},
            format="json",
        )
        self.assertEqual(substituido.status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get(detalhe).data["cidade"], "Olinda")
        atualizado = self.client.patch(detalhe, {"cidade": "Belém"}, format="json")
        self.assertEqual(atualizado.status_code, status.HTTP_200_OK)
        self.assertEqual(atualizado.data["cidade"], "Belém")
        self.assertEqual(self.client.delete(detalhe).status_code, status.HTTP_204_NO_CONTENT)

    def test_crud_cuidados(self):
        rota = "/api/cuidados/"
        criado = self.client.post(
            rota,
            {"planta": self.planta.pk, "tipo": "adubacao", "observacao": "Composto"},
            format="json",
        )
        self.assertEqual(criado.status_code, status.HTTP_201_CREATED)
        detalhe = f"{rota}{criado.data['id']}/"
        self.assertEqual(self.client.get(detalhe).data["planta_nome"], self.planta.nome)
        self.assertEqual(self.client.get(rota).status_code, status.HTTP_200_OK)
        substituido = self.client.put(
            detalhe,
            {"planta": self.planta.pk, "tipo": "poda", "observacao": "Poda leve"},
            format="json",
        )
        self.assertEqual(substituido.status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get(detalhe).data["tipo"], "poda")
        atualizado = self.client.patch(detalhe, {"observacao": "Composto orgânico"}, format="json")
        self.assertEqual(atualizado.status_code, status.HTTP_200_OK)
        self.assertEqual(atualizado.data["observacao"], "Composto orgânico")
        self.assertEqual(self.client.delete(detalhe).status_code, status.HTTP_204_NO_CONTENT)
