#!/usr/bin/env python3
"""
Validador estrutural do workflow exportado do n8n.

NÃO sobe servidor, NÃO chama API. Só carrega o JSON e checa que a estrutura
mínima esperada existe e é consistente. É o primeiro nível de "teste" que o Téo
deixou — bem básico, serve de baseline pro time novo.

Uso:
    python tests/validate_workflow.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WORKFLOW = os.path.join(HERE, "..", "workflows", "jurisflow-intake-v0.json")


def main():
    failures = []

    # 1. Parseia
    with open(WORKFLOW, encoding="utf-8") as f:
        wf = json.load(f)
    print(f"[ok] JSON parseou: {os.path.basename(WORKFLOW)}")

    nodes = wf.get("nodes", [])
    connections = wf.get("connections", {})
    node_names = {n["name"] for n in nodes}
    node_types = [n.get("type") for n in nodes]

    def check(cond, msg):
        if cond:
            print(f"[ok] {msg}")
        else:
            print(f"[FALHA] {msg}")
            failures.append(msg)

    # 2. Tem array de nodes e dict de connections
    check(isinstance(nodes, list) and len(nodes) > 0, f"nodes[] presente ({len(nodes)} nós)")
    check(isinstance(connections, dict) and len(connections) > 0, "connections{} presente")

    # 3. Tem um node Webhook
    check("n8n-nodes-base.webhook" in node_types, "tem node Webhook")

    # 4. Tem um node de classificação por LLM
    check("n8n-nodes-base.openAi" in node_types, "tem node de classificação LLM (OpenAI)")

    # 5. Tem um Switch
    check("n8n-nodes-base.switch" in node_types, "tem node Switch")

    # 6. Tem >= 4 alvos de roteamento (nós Slack)
    slack_nodes = [n for n in nodes if n.get("type") == "n8n-nodes-base.slack"]
    check(len(slack_nodes) >= 4, f">= 4 alvos de roteamento Slack (achou {len(slack_nodes)})")

    # 7. Switch tem >= 4 regras de saída
    switch_node = next((n for n in nodes if n.get("type") == "n8n-nodes-base.switch"), None)
    rules = (switch_node or {}).get("parameters", {}).get("rules", {}).get("rules", [])
    check(len(rules) >= 4, f"Switch tem >= 4 regras de saída (achou {len(rules)})")

    # 8. Toda connection referencia nós que existem (origem e destino)
    dangling = []
    for src, conn in connections.items():
        if src not in node_names:
            dangling.append(f"origem inexistente: {src}")
        for branch in conn.get("main", []):
            for link in branch:
                if link.get("node") not in node_names:
                    dangling.append(f"destino inexistente: {link.get('node')} (de {src})")
    check(not dangling, "todas as connections referenciam nós existentes"
          + ("" if not dangling else f" -> {dangling}"))

    # 9. IDs de nós são únicos
    ids = [n.get("id") for n in nodes]
    check(len(ids) == len(set(ids)), "IDs de nós são únicos")

    print()
    if failures:
        print(f"RESULTADO: {len(failures)} falha(s).")
        sys.exit(1)
    print("RESULTADO: workflow estruturalmente válido. Todas as checagens passaram.")


if __name__ == "__main__":
    main()
