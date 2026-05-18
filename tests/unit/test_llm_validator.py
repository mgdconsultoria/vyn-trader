"""Testes validação LLM."""

from llm.response_validator import validar_resposta_llm


def test_json_valido():
    texto = '{"parecer": "CONCORDA", "explicacao": "Ok", "inconsistencias": []}'
    decisao = validar_resposta_llm(texto, "test", "abc", 100)
    assert decisao is not None
    assert decisao.parecer == "CONCORDA"


def test_json_invalido_nao_quebra():
    decisao = validar_resposta_llm("texto inválido", "test", "abc", 100)
    assert decisao is None
