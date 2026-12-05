# FeiraLivre QR

Catálogo digital da banca da feira livre, gerado de uma planilha simples:
você edita os preços do dia, gera a página e cola o QR Code na banca.
O cliente monta a sacola tocando nos produtos e envia o pedido pronto
no seu WhatsApp — sem aplicativo, sem cadastro, sem taxa.

## Ideia inédita

13 milhão de feirantes no Brasil vendem por caderno e voz. Ferramenta de
catálogo para feira livre com QR + sacola no WhatsApp **não existe no
GitHub** (busca por "feira livre catálogo" = 0 resultados). Simples,
surreal de útil e monetizável: R$ 29/mês por banca é troco perto do
prejuízo de um cliente que desiste da fila.

## Como rodar

```powershell
python feiralivre.py --csv exemplo.csv --banca "Banca do Zé" --whatsapp 32998523628
```

Gera a pasta `site/` com `index.html` — hospede em qualquer lugar
(GitHub Pages, Netlify) ou abra o arquivo direto. O QR Code da banca
aponta para o WhatsApp do feirante.

Coluna do CSV: `produto,preco,unidade` (use ponto como separador decimal no CSV, ex.: `6.50`).

## Stack

Python 3 stdlib apenas. QR Code via api.qrserver.com (imagem incorporada
na página; para uso 100% offline, gere o QR com a lib `qrcode`/`segno`).

## Próximos passos

- Etiquetas QR por produto para colar na banca
- Preço do dia com validade ("preços de sábado, 20/12")
- Modo "promoção do dia" com destaque visual
- Multi-bancas: um catálogo só por feira, com filtro por banca
