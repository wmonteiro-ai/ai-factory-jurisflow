#!/usr/bin/env python3
"""
Teste da LÓGICA de classificação + roteamento com um LLM MOCKADO.

NUNCA chama a OpenAI/Anthropic de verdade. O `MockClassifier` simula o que o
modelo devolveria (um JSON com area + urgencia) com uma heurística de palavras-
chave, e o `route()` reproduz a regra do Switch do n8n (exact match por área).

Isso permite testar a decisão de roteamento de forma determinística e offline.

Roda direto (`python tests/test_routing.py`) ou via pytest
(`python -m pytest tests/test_routing.py -v`).
"""
import json
import sys
import unicodedata

# Área jurídica -> canal do Slack (espelha o Switch do workflow)
AREA_TO_CHANNEL = {
    "Trabalhista": "#juris-trabalhista",
    "Cível": "#juris-civel",
    "Tributário": "#juris-tributario",
    "Criminal": "#juris-criminal",
    "Consumidor": "#juris-consumidor",
}
FALLBACK_CHANNEL = "#juris-civel"  # Switch fallbackOutput aponta pro Cível (output 1)


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return s


class MockClassifier:
    """Finge ser o node OpenAI: recebe a descrição e devolve um JSON string,
    igualzinho ao formato que o prompt real pede. Heurística simples só pro teste."""

    KEYWORDS = [
        ("Criminal", ["preso", "flagrante", "inquerito", "custodia", "crime", "estelionato", "intimacao"]),
        ("Trabalhista", ["demitid", "rescis", "fgts", "carteira", "hora extra", "assedio moral", "verbas"]),
        ("Tributário", ["icms", "iss", "receita", "imposto", "execucao fiscal", "multa", "malha fina", "tributo"]),
        ("Consumidor", ["defeito", "loja", "plano de saude", "garantia", "troca", "cobranca indevida", "banco"]),
        ("Cível", ["divorcio", "inventario", "vizinho", "partilha", "guarda", "contrato", "heranca", "terreno"]),
    ]

    URGENCY = [
        ("alta", ["preso", "flagrante", "custodia", "amanha", "vence em", "prazo", "urgente", "negou"]),
        ("baixa", ["duvida", "queria saber", "gostaria de informacao"]),
    ]

    def classify(self, descricao: str) -> str:
        n = _norm(descricao)
        area = "Cível"  # default do mock
        for candidate, kws in self.KEYWORDS:
            if any(k in n for k in kws):
                area = candidate
                break
        urgencia = "média"
        for level, kws in self.URGENCY:
            if any(k in n for k in kws):
                urgencia = level
                break
        return json.dumps({"area": area, "urgencia": urgencia}, ensure_ascii=False)


def route(llm_output: str) -> str:
    """Reproduz Parse Classificação + Switch Área do n8n.
    DÍVIDA TÉCNICA replicada de propósito: JSON.parse cru e exact match por área."""
    parsed = json.loads(llm_output)            # sem try/catch, igual ao node real
    area = parsed["area"]
    return AREA_TO_CHANNEL.get(area, FALLBACK_CHANNEL)  # exact match -> fallback Cível


# ----------------------------- TESTES -----------------------------
clf = MockClassifier()


def test_trabalhista():
    out = clf.classify("Fui demitida sem justa causa e não recebi as verbas rescisórias nem o FGTS.")
    assert route(out) == "#juris-trabalhista"


def test_criminal_alta():
    out = clf.classify("Meu irmão foi preso em flagrante e a audiência de custódia é amanhã.")
    parsed = json.loads(out)
    assert parsed["area"] == "Criminal"
    assert parsed["urgencia"] == "alta"
    assert route(out) == "#juris-criminal"


def test_tributario():
    out = clf.classify("Recebi uma execução fiscal de ICMS e o prazo de defesa vence em 5 dias.")
    assert route(out) == "#juris-tributario"


def test_consumidor():
    out = clf.classify("Comprei uma geladeira com defeito e a loja se recusa a trocar.")
    assert route(out) == "#juris-consumidor"


def test_civel():
    out = clf.classify("Quero dar entrada no divórcio, tem partilha de apartamento e guarda.")
    assert route(out) == "#juris-civel"


def test_switch_fragil_cai_no_fallback():
    """Demonstra a dívida do exact-match: área em minúsculo NÃO casa e vai pro fallback."""
    bad = json.dumps({"area": "civel", "urgencia": "baixa"})  # minúsculo, sem acento
    assert route(bad) == FALLBACK_CHANNEL  # roteou errado em silêncio (exatamente o bug do Téo)


def _run_standalone():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    passed = 0
    for t in tests:
        try:
            t()
            print(f"[PASS] {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"[FAIL] {t.__name__}: {e}")
    print(f"\n{passed}/{len(tests)} testes passaram.")
    return 0 if passed == len(tests) else 1


if __name__ == "__main__":
    sys.exit(_run_standalone())
