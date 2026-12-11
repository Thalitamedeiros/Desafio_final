from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from .models import Cuidado, Especie, Planta, Usuario
from .serializers import (
    CuidadoSerializer,
    EspecieSerializer,
    PlantaSerializer,
    UsuarioSerializer,
)


def criar_especie(**extra):
    dados = {
        "nome_popular": "Manjericão",
        "nome_cientifico": "Ocimum basilicum",
        "luminosidade": Especie.Luminosidade.SOL_PLENO,
        "rega_recomendada_dias": 2,
    }
    dados.update(extra)
    return Especie.objects.create(**dados)


def criar_usuario(**extra):
    dados = {"nome": "Maria Silva", "email": "maria@exemplo.com", "cidade": "São Luís"}
    dados.update(extra)
    return Usuario.objects.create(**dados)


def criar_planta(**extra):
    dados = {
        "nome": "Manjericão da varanda",
        "canteiro": "A1",
        "data_plantio": timezone.localdate() - timedelta(days=10),
    }
    dados.update(extra)
    return Planta.objects.create(**dados)


class EspecieSerializerTests(TestCase):
    def payload(self, **extra):
        dados = {
            "nome_popular": "Hortelã",
            "nome_cientifico": "Mentha spicata",
            "luminosidade": "meia_sombra",
            "rega_recomendada_dias": 3,
        }
        dados.update(extra)
        return dados

    def test_envia_os_campos_esperados(self):
        especie = criar_especie()
        dados = EspecieSerializer(especie).data

        self.assertEqual(
            set(dados.keys()),
            {"id", "nome_popular", "nome_cientifico", "luminosidade",
             "rega_recomendada_dias", "total_plantas"},
        )
        self.assertEqual(dados["luminosidade"], "sol_pleno")
        self.assertEqual(dados["total_plantas"], 0)

    def test_total_plantas_conta_o_relacionamento(self):
        especie = criar_especie()
        criar_planta(especie=especie)
        criar_planta(nome="Outra", especie=especie)

        self.assertEqual(EspecieSerializer(especie).data["total_plantas"], 2)

    def test_recebe_dados_validos_e_salva(self):
        serializer = EspecieSerializer(data=self.payload())

        self.assertTrue(serializer.is_valid(), serializer.errors)
        especie = serializer.save()
        self.assertEqual(especie.nome_cientifico, "Mentha spicata")

    def test_nome_cientifico_precisa_de_genero_e_especie(self):
        serializer = EspecieSerializer(data=self.payload(nome_cientifico="Mentha"))

        self.assertFalse(serializer.is_valid())
        self.assertIn("gênero e espécie", serializer.errors["nome_cientifico"][0])

    def test_nome_cientifico_duplicado_ignora_maiusculas(self):
        criar_especie(nome_cientifico="Mentha spicata")
        serializer = EspecieSerializer(
            data=self.payload(nome_cientifico="MENTHA SPICATA")
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["nome_cientifico"][0],
            "Já existe uma espécie com este nome científico.",
        )

    def test_atualizar_sem_mudar_o_nome_cientifico_nao_da_erro_de_duplicado(self):
        especie = criar_especie()
        serializer = EspecieSerializer(
            especie, data={"rega_recomendada_dias": 5}, partial=True
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_rega_fora_do_intervalo_e_invalida(self):
        serializer = EspecieSerializer(data=self.payload(rega_recomendada_dias=61))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["rega_recomendada_dias"][0],
            "A rega recomendada deve ser entre 1 e 60 dias.",
        )

    def test_luminosidade_invalida(self):
        serializer = EspecieSerializer(data=self.payload(luminosidade="escuro"))

        self.assertFalse(serializer.is_valid())
        self.assertIn("luminosidade", serializer.errors)

    def test_id_enviado_pelo_cliente_e_ignorado(self):
        serializer = EspecieSerializer(data=self.payload(id=999))

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertNotIn("id", serializer.validated_data)


class UsuarioSerializerTests(TestCase):
    def payload(self, **extra):
        dados = {"nome": "João Souza", "email": "joao@exemplo.com", "cidade": "Imperatriz"}
        dados.update(extra)
        return dados

    def test_envia_os_campos_esperados(self):
        dados = UsuarioSerializer(criar_usuario()).data

        self.assertEqual(
            set(dados.keys()),
            {"id", "nome", "email", "cidade", "data_cadastro", "total_plantas"},
        )
        self.assertEqual(dados["data_cadastro"], str(timezone.localdate()))

    def test_recebe_dados_validos_e_salva_email_em_minusculas(self):
        serializer = UsuarioSerializer(data=self.payload(email="Joao@Exemplo.COM"))

        self.assertTrue(serializer.is_valid(), serializer.errors)
        usuario = serializer.save()
        self.assertEqual(usuario.email, "joao@exemplo.com")

    def test_email_invalido(self):
        serializer = UsuarioSerializer(data=self.payload(email="isso-nao-e-email"))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(serializer.errors["email"][0], "Informe um e-mail válido.")

    def test_email_duplicado_ignora_maiusculas(self):
        criar_usuario(email="ana@exemplo.com")
        serializer = UsuarioSerializer(data=self.payload(email="ANA@exemplo.com"))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["email"][0],
            "Já existe um usuário cadastrado com este e-mail.",
        )

    def test_nome_muito_curto(self):
        serializer = UsuarioSerializer(data=self.payload(nome="Jo"))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["nome"][0], "O nome deve ter pelo menos 3 caracteres."
        )

    def test_data_cadastro_e_somente_leitura(self):
        serializer = UsuarioSerializer(data=self.payload(data_cadastro="2000-01-01"))

        self.assertTrue(serializer.is_valid(), serializer.errors)
        usuario = serializer.save()
        self.assertEqual(usuario.data_cadastro, timezone.localdate())


class CuidadoSerializerTests(TestCase):
    def setUp(self):
        self.planta = criar_planta()

    def payload(self, **extra):
        dados = {
            "planta": self.planta.id,
            "tipo": "rega",
            "data_hora": (timezone.now() - timedelta(hours=1)).isoformat(),
            "observacao": "Regada pela manhã",
            "quantidade_agua_ml": 300,
        }
        dados.update(extra)
        return dados

    def test_envia_campos_legiveis(self):
        cuidado = Cuidado.objects.create(planta=self.planta, tipo="poda")
        dados = CuidadoSerializer(cuidado).data

        self.assertEqual(dados["planta"], self.planta.id)
        self.assertEqual(dados["planta_nome"], "Manjericão da varanda")
        self.assertEqual(dados["tipo"], "poda")
        self.assertEqual(dados["tipo_display"], "Poda")

    def test_recebe_rega_valida_e_salva(self):
        serializer = CuidadoSerializer(data=self.payload())

        self.assertTrue(serializer.is_valid(), serializer.errors)
        cuidado = serializer.save()
        self.assertEqual(cuidado.planta, self.planta)
        self.assertEqual(cuidado.quantidade_agua_ml, 300)

    def test_planta_inexistente_devolve_mensagem_clara(self):
        serializer = CuidadoSerializer(data=self.payload(planta=99999))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["planta"][0], "A planta informada (id 99999) não existe."
        )

    def test_planta_com_tipo_errado(self):
        serializer = CuidadoSerializer(data=self.payload(planta="abc"))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["planta"][0], "O id da planta deve ser um número inteiro."
        )

    def test_agua_so_vale_para_rega(self):
        serializer = CuidadoSerializer(data=self.payload(tipo="poda"))

        self.assertFalse(serializer.is_valid())
        self.assertIn("quantidade_agua_ml", serializer.errors)

    def test_poda_sem_agua_e_valida(self):
        serializer = CuidadoSerializer(
            data=self.payload(tipo="poda", quantidade_agua_ml=None)
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_data_hora_no_futuro_e_invalida(self):
        futuro = (timezone.now() + timedelta(days=1)).isoformat()
        serializer = CuidadoSerializer(data=self.payload(data_hora=futuro))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["data_hora"][0],
            "A data e hora do cuidado não pode estar no futuro.",
        )

    def test_cuidado_antes_do_plantio_e_invalido(self):
        antigo = (timezone.now() - timedelta(days=60)).isoformat()
        serializer = CuidadoSerializer(data=self.payload(data_hora=antigo))

        self.assertFalse(serializer.is_valid())
        self.assertIn("data_hora", serializer.errors)

    def test_quantidade_de_agua_acima_do_limite(self):
        serializer = CuidadoSerializer(data=self.payload(quantidade_agua_ml=10001))

        self.assertFalse(serializer.is_valid())
        self.assertIn("quantidade_agua_ml", serializer.errors)


class PlantaSerializerTests(TestCase):
    def payload(self, **extra):
        dados = {
            "nome": "Alface",
            "canteiro": "B2",
            "local": "externo",
            "quantidade": 5,
            "frequencia_rega_dias": 2,
            "precisa_sol": True,
            "status": "germinando",
            "data_plantio": str(timezone.localdate() - timedelta(days=5)),
        }
        dados.update(extra)
        return dados

    def test_resposta_traz_id_e_dados_completos_dos_relacionamentos(self):
        especie = criar_especie()
        usuario = criar_usuario()
        planta = criar_planta(especie=especie, usuario=usuario)

        dados = PlantaSerializer(planta).data

        self.assertEqual(dados["especie_id"], especie.id)
        self.assertEqual(dados["especie"]["nome_popular"], "Manjericão")
        self.assertEqual(dados["usuario_id"], usuario.id)
        self.assertEqual(dados["usuario"]["email"], "maria@exemplo.com")

    def test_planta_sem_relacionamentos_devolve_nulo(self):
        dados = PlantaSerializer(criar_planta()).data

        self.assertIsNone(dados["especie_id"])
        self.assertIsNone(dados["especie"])
        self.assertIsNone(dados["usuario_id"])
        self.assertIsNone(dados["usuario"])

    def test_recebe_especie_id_e_usuario_id_e_salva_as_chaves(self):
        especie = criar_especie()
        usuario = criar_usuario()
        serializer = PlantaSerializer(
            data=self.payload(especie_id=especie.id, usuario_id=usuario.id)
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        planta = serializer.save()
        self.assertEqual(planta.especie, especie)
        self.assertEqual(planta.usuario, usuario)

    def test_especie_id_inexistente_devolve_mensagem_clara(self):
        serializer = PlantaSerializer(data=self.payload(especie_id=99999))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["especie_id"][0],
            "A espécie informada (id 99999) não existe.",
        )

    def test_usuario_id_inexistente_devolve_mensagem_clara(self):
        serializer = PlantaSerializer(data=self.payload(usuario_id=99999))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["usuario_id"][0],
            "O usuário informado (id 99999) não existe.",
        )

    def test_especie_id_com_tipo_errado(self):
        serializer = PlantaSerializer(data=self.payload(especie_id="abc"))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["especie_id"][0],
            "O id da espécie deve ser um número inteiro.",
        )

    def test_patch_troca_so_a_especie_e_mantem_o_resto(self):
        antiga = criar_especie()
        nova = criar_especie(nome_popular="Hortelã", nome_cientifico="Mentha spicata")
        planta = criar_planta(especie=antiga)

        serializer = PlantaSerializer(planta, data={"especie_id": nova.id}, partial=True)

        self.assertTrue(serializer.is_valid(), serializer.errors)
        planta = serializer.save()
        self.assertEqual(planta.especie, nova)
        self.assertEqual(planta.nome, "Manjericão da varanda")

    def test_especie_aninhada_e_somente_leitura(self):
        serializer = PlantaSerializer(
            data=self.payload(especie={"nome_popular": "X", "nome_cientifico": "X y"})
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertNotIn("especie", serializer.validated_data)

    def test_data_plantio_no_futuro_e_invalida(self):
        futuro = str(timezone.localdate() + timedelta(days=3))
        serializer = PlantaSerializer(data=self.payload(data_plantio=futuro))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["data_plantio"][0],
            "A data de plantio não pode estar no futuro.",
        )

    def test_frequencia_de_rega_fora_do_intervalo(self):
        serializer = PlantaSerializer(data=self.payload(frequencia_rega_dias=61))

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["frequencia_rega_dias"][0],
            "A frequência de rega deve ser entre 1 e 60 dias.",
        )

    def test_ultima_rega_antes_do_plantio_e_invalida(self):
        serializer = PlantaSerializer(
            data=self.payload(ultima_rega=str(timezone.localdate() - timedelta(days=30)))
        )

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            serializer.errors["ultima_rega"][0],
            "A última rega não pode ser anterior à data de plantio.",
        )

    def test_campos_automaticos_sao_somente_leitura(self):
        serializer = PlantaSerializer(
            data=self.payload(id=999, criado_em="2000-01-01T00:00:00Z")
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertNotIn("id", serializer.validated_data)
        self.assertNotIn("criado_em", serializer.validated_data)

  
