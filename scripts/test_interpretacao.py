"""Testes locais, sem MCP, rede ou créditos."""
import unittest
from fluxo import check_direction, check_test


class DirectionTests(unittest.TestCase):
    def setUp(self):
        self.fala = dict(texto="Quem bateu? Ah, é você!",
                         prompt="[curious] Quem bateu? [relieved] Ah, é você!")

    def test_transicao(self):
        for model in ("eleven_v4", "eleven_v3"):
            check_direction(self.fala, model)

    def test_projecao(self):
        for tag in ("whisper", "whispers", "whispering", "weak voice", "voz fraca",
                    "sussurrando", "softly", "VOZ BAIXA", "voz débil", "hushed"):
            with self.subTest(tag=tag), self.assertRaisesRegex(ValueError, "voz fraca"):
                check_direction(dict(texto="Vem!", prompt=f"[{tag}] Vem!"), "eleven_v4")

    def test_excecao_local(self):
        item = dict(texto="Vem!", prompt="[whispers] Vem!", excecao_vocal="Pedido explícito para F02")
        check_direction(item, "eleven_v4")

    def test_modelo_sem_tags(self):
        with self.assertRaisesRegex(ValueError, "modelo"):
            check_direction(self.fala, "eleven_multilingual_v2")
        check_direction(dict(texto="Oi"), "eleven_multilingual_v2")

    def test_texto_protegido(self):
        for prompt in ("[curious Quem bateu? Ah, é você!", "Quem chegou? Ah, é você!", "[]"):
            with self.assertRaises(ValueError):
                check_direction(dict(self.fala, prompt=prompt), "eleven_v4")

    def test_antes_de_gastar(self):
        job = dict(autorizado=True, modelo="teste", objetivo="interpretação", model_id="eleven_v4",
                   voice_id="fixture", texto="Vem!", prompt="[voz fraca] Vem!",
                   estimate={"credits": 10, "generations_count": 2})
        with self.assertRaisesRegex(ValueError, "voz fraca"):
            check_test(dict(teste=job, testes=[]))


if __name__ == "__main__":
    unittest.main()
