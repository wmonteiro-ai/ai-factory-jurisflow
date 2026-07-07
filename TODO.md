# TODO — Caminho para Produção (JurisFlow Intake Router)

Baseado na dívida técnica documentada em `README.md` e nas metas/restrições do `BRIEFING.md`
(SLA de 60s P95, auditoria real, orçamento de US$120/mês, LGPD, sigilo profissional).

## 1. Segurança e credenciais (bloqueador, fazer primeiro)

- [ ] Rotacionar a chave da OpenAI usada no protótipo (era conta pessoal do Téo) e criar chave
      própria da JurisFlow.
- [ ] Remover a API key e o webhook secret hardcoded do `workflows/jurisflow-intake-v0.json` —
      mover para **Credenciais do n8n** (não variável de ambiente simples, para não vazar de novo
      em outro export).
- [ ] Gerar novo `JURISFLOW_WEBHOOK_SECRET` e validar a assinatura do webhook no fluxo (hoje não é
      validada, é só recebida).
- [ ] Configurar credencial real do Slack (bot token do workspace JurisFlow) via n8n Credentials.
- [ ] Adicionar `.env` (preenchido) ao `.gitignore` se ainda não tiver sido versionado por engano —
      conferir histórico do git.

## 2. Confiabilidade do fluxo

- [ ] Envolver o `JSON.parse` do nó `Parse Classificação` em try/catch; em caso de falha, cair em
      um caminho de erro explícito (não deixar o workflow quebrar silenciosamente).
- [ ] Definir política de retry para timeout da OpenAI (hoje só aumenta o timeout manualmente).
- [ ] Adicionar fila/registro de "falha de classificação" com fallback humano (ex: manda pro Slack
      genérico "#juris-triagem-manual" avisando que o caso não foi classificado automaticamente).
- [ ] Corrigir o `Switch Área` para normalizar a saída do LLM (lowercase, trim, remoção de acento)
      antes de comparar — hoje `civil`/`Civel`/`cível` cai tudo no fallback e roteia errado.
- [ ] Avaliar usar **Claude (Anthropic)** como fallback de classificação se a OpenAI cair (ideia já
      anotada em `docs/notas-teo.md`, nunca implementada) — também serve como diversificação de
      fornecedor dentro do orçamento.

## 3. Auditoria real (meta explícita do briefing)

- [ ] Substituir o nó `Audit (TODO Postgres/Airtable)` (NoOp) por gravação real em Postgres.
- [ ] Persistir por classificação: área, urgência, custo estimado de tokens, timestamp,
      taxa de fallback humano (conforme pedido da Renata para o pitch ao Comitê).
- [ ] Definir schema com mascaramento: nunca gravar CPF em texto puro (ver item de LGPD abaixo).
- [ ] Escolher hosting do Postgres dentro do orçamento de US$120/mês (Render/Railway/Fly.io têm
      planos gerenciados de banco baratos — validar custo real).

## 4. LGPD e sigilo profissional (não negociável — falar com a Dra. Heloísa/DPO antes de persistir)

- [ ] Mascarar CPF e dados sensíveis antes de qualquer log ou mensagem de Slack (ex: exibir só os
      3 últimos dígitos).
- [ ] Definir política de retenção e base legal dos dados persistidos com o Jurídico/DPO.
- [ ] Revisar o prompt enviado à OpenAI/Anthropic: garantir que não se envie mais dado do que o
      necessário para classificar área + urgência (minimizar exposição do teor confidencial do
      caso ao provedor de LLM).
- [ ] Confirmar se o provedor de LLM escolhido tem contrato/DPA compatível com dado sensível
      (saúde, situação financeira, processo criminal podem aparecer na descrição do caso).

## 5. Infraestrutura e produção

- [ ] Sair de `WEBHOOK_URL=http://localhost:5678/` — decidir hosting entre Render, Railway,
      Fly.io ou n8n Cloud (conforme provedores permitidos no briefing).
- [ ] Configurar TLS/HTTPS (hoje é `N8N_PROTOCOL=http` só em loopback).
- [ ] Trocar a imagem fixa `n8nio/n8n:2.28.7` (ok manter fixada, mas definir processo de update
      controlado — não usar `:latest`).
- [ ] Definir controle de acesso ao editor do n8n em produção (hoje é só a conta de dono local).
- [ ] Confirmar orçamento real: somar custo de hosting + Postgres + observabilidade dentro do teto
      de US$120/mês (hoje ninguém mede consumo de token — ver item de observabilidade).

## 6. Observabilidade e custo

- [ ] Instrumentar contagem de tokens/custo por classificação (persistir junto com a auditoria).
- [ ] Definir healthcheck do n8n e alerta de queda (hoje não existe nenhum).
- [ ] Definir dashboard ou relatório simples de SLA (tempo do webhook até a notificação Slack) para
      comprovar o P95 de 60s prometido no briefing.

## 7. Testes

- [ ] Ampliar `tests/` para cobrir os casos de erro (timeout, JSON malformado, resposta fora do
      enum esperado) além do roteamento feliz já coberto.
- [ ] Criar teste de ponta a ponta contra uma instância n8n real (os scripts atuais mockam o LLM e
      não tocam o n8n de fato).
- [ ] Adicionar teste de regressão para o bug do Switch frágil, validando a versão corrigida
      (normalização de string) e não só documentando o bug atual.

## 8. Antes do pitch ao Comitê de Produto

- [ ] Consolidar métricas reais de teste (SLA observado, custo por classificação, taxa de fallback
      humano) para o pitch da Renata + CTO + Diretor Jurídico.
- [ ] Preparar demonstração ao vivo do fluxo corrigido (sem os problemas de segurança/PII do
      protótipo original).
