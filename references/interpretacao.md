# Transições de interpretação

A voz continua sendo da mesma pessoa. Mude a intenção quando algo acontece. Use Gabriel para a narração e mantenha a voz própria de cada personagem. A projeção deve continuar clara e presente, inclusive no suspense. Evite sussurro, voz fraca, soprosa ou quase inaudível, inclusive sinônimos, traduções e pedidos indiretos de baixar o volume. Só abra exceção se o usuário pedir especificamente esse efeito para aquela fala.

## Escolha o ponto de mudança

1. Leia o trecho completo. Identifique o que o falante acredita no começo e a palavra em que descobre algo. Se nada muda, comece sem tags. Uma pausa natural costuma bastar.
2. Se o modelo aceitar tags, posicione uma instrução curta imediatamente antes do trecho afetado. Comece pelo estado de entrada ou pela leitura natural. Mantenha a direção até a próxima mudança. Evite uma tag por frase ou alternâncias sem causa.
3. Para uma transição gradual, use um estado intermediário apenas quando o texto sustentar essa passagem. Para uma surpresa, faça a mudança diretamente na revelação. Volume, velocidade e emoção são decisões diferentes. Não use silêncio ou perda de projeção como atalho para tensão.
4. Na volta à conversa, indique a nova atitude, por exemplo `[confident]` para uma conclusão segura. Não presuma que pontuação, fim de frase ou uma tag de pausa reinicia o tom. Em outra chamada, restabeleça a intenção necessária. Use uma mesma tomada para o arco de um falante quando possível.
5. Ouça a curva inteira em volume fixo. Rejeite uma mudança se a voz some, troca de identidade, a indicação é pronunciada ou a emoção chega antes do motivo. Simplifique a direção antes de cogitar nova geração. Uma nova chamada exige orçamento disponível.

## Exemplos de direção em português

| Situação | Prompt para modelo compatível |
| --- | --- |
| Curiosidade vira surpresa ao ver a chave | `[curious] O que tinha na caixa? [surprised] A chave da minha casa!` |
| Suspense com projeção constante | `O elevador parou. [serious] O prédio só tinha oito andares.` |
| Dúvida até reconhecer quem chegou | `[curious] Quem bateu? [relieved] Ah, é você! [warmly] Entra!` |
| Uma certeza se desfaz | `[confident] Era só virar à direita. [confused] Cadê a ponte?` |

Guarde o texto sem tags em `texto`. Só o `prompt` de síntese inclui instruções. As duas versões precisam conservar as mesmas palavras e pontuação. Exemplo de fala para a etapa de elenco:

```json
{"id":"F01","cena":"C01","papel":"NARRADOR","at":0.4,
 "texto":"O que tinha na caixa? A chave da minha casa!",
 "intencao":"A curiosidade vira surpresa quando reconhece a chave",
 "prompt":"[curious] O que tinha na caixa? [surprised] A chave da minha casa!"}
```

## Antes de enviar ao MCP

Confira o guia ativo e a [orientação oficial sobre audio tags](https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/how-do-audio-tags-work-with-eleven-v3-and-v4). O verificador admite tags com `eleven_v4` e `eleven_v3`. Para modelos sem suporte, use texto limpo e dirija pela pontuação autorizada. Não envie colchetes de rubrica ao sintetizador. Reserve colchetes para tags no prompt, separando anotações editoriais. Não envie tags de câmera ou música.

Use `fluxo.py elenco producao.json` antes de sintetizar e `fluxo.py teste producao.json` antes de um teste pago. Para voz avulsa com tags use `fluxo.py fala fala.json` com `texto`, `prompt` e `model_id` na raiz. Se houver pedido explícito de sussurro ou voz fraca, registre a instrução original em `excecao_vocal` na própria fala ou teste. Não infira exceção de “terror”, “íntimo” ou “mistério”. O filtro cobre termos frequentes. A revisão de intenção e a escuta continuam necessárias.

Ao aceitar a tomada, copie para `tomada.prompt` exatamente o que foi enviado. Uma troca de direção invalida apenas as tomadas afetadas. Nos diálogos, envie cada falante separadamente e componha interrupções com o tempo real na montagem. Não use tag para substituir a troca de locutor. Nunca mande as tags para as legendas, o índice de palavras ou o rig.
