# Changelog

## [v0.2] (Téo)
- Adicionado canal/área Consumidor (agora são 5 áreas)
- Adicionado parse de urgência (alta/média/baixa) no node `Parse Classificação`
- Branch paralelo de audit (ainda NoOp — TODO Postgres/Airtable)
- Fix: `maxTokens` ajustado para 40 (pra caber o JSON de saída)

## [v0.1] (Téo)
- Versão inicial: classifica em 4 áreas (Trabalhista, Cível, Tributário, Criminal)
- Webhook do formulário → OpenAI → Switch → Slack
