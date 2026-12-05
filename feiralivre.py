#!/usr/bin/env python3
"""FeiraLivre QR: gera catálogo digital da banca a partir de CSV simples."""
import argparse
import csv
import html
import urllib.parse
from pathlib import Path

HERE = Path(__file__).parent

DEMO = [
    ("Tomate", "6,50", "kg"),
    ("Cebola", "4,99", "kg"),
    ("Batata inglesa", "5,49", "kg"),
    ("Alface crespa", "3,50", "un"),
    ("Cenoura", "4,25", "kg"),
    ("Banana prata", "7,90", "kg"),
    ("Maçã gala", "9,90", "kg"),
    ("Ovos caipira (dúzia)", "14,00", "dz"),
]


def preco_float(txt: str) -> float:
    return float(txt.replace(".", "").replace(",", ".")) if txt.count(",") == 1 and txt.count(".") >= 1 else float(txt.replace(",", "."))


def ler_csv(path: Path):
    itens = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            itens.append((row["produto"].strip(), row["preco"].strip(), row.get("unidade", "un").strip()))
    return itens


def gerar(itens, banca: str, whatsapp: str, saida: Path) -> Path:
    numero = "".join(c for c in whatsapp if c.isdigit())
    if numero and not numero.startswith("55"):
        numero = "55" + numero
    cards = []
    for nome, preco_txt, un in itens:
        valor = preco_float(preco_txt)
        fmt = f"R$ {valor:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")
        cards.append(
            f'<button class="card" data-nome="{html.escape(nome)}" data-preco="{valor:.2f}">'
            f'<span class="nome">{html.escape(nome)}</span>'
            f'<span class="preco">{fmt} <small>/ {html.escape(un)}</small></span>'
            f'<span class="add">+ sacola</span></button>'
        )
    wa_banca = f"https://wa.me/{numero}" if numero else "#"
    qr = ""
    if numero:
        qr = ('<img class="qr" alt="QR Code do WhatsApp da banca" src="https://api.qrserver.com/v1/create-qr-code/'
              f'?size=180x180&data={urllib.parse.quote(wa_banca)}">')
    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(banca)} — Feira Livre</title>
<style>
  body {{ font-family: system-ui, Arial, sans-serif; margin: 0; background: #f6f8f3; color: #1a2b1a; }}
  header {{ background: #14532d; color: #fff; padding: 20px 16px; text-align: center; }}
  header h1 {{ margin: 0; font-size: 24px; }}
  header p {{ margin: 6px 0 0; opacity: .85; font-size: 14px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; padding: 16px; max-width: 900px; margin: 0 auto; }}
  .card {{ border: 2px solid #d9e6d0; background: #fff; border-radius: 14px; padding: 14px; text-align: left; cursor: pointer; font: inherit; }}
  .card.ativo {{ border-color: #16a34a; background: #f0fdf4; }}
  .nome {{ display: block; font-weight: 700; font-size: 16px; }}
  .preco {{ display: block; margin-top: 6px; color: #15803d; font-weight: 700; font-size: 18px; }}
  .add {{ display: inline-block; margin-top: 8px; font-size: 12px; background: #dcfce7; color: #166534; border-radius: 999px; padding: 3px 10px; }}
  .card.ativo .add {{ background: #16a34a; color: #fff; }}
  footer {{ text-align: center; padding: 10px 16px 40px; }}
  .enviar {{ display: inline-block; background: #16a34a; color: #fff; padding: 14px 26px; border-radius: 999px; text-decoration: none; font-weight: 700; font-size: 16px; }}
  .qr {{ display: block; margin: 18px auto 6px; width: 150px; height: 150px; }}
  .hint {{ color: #64748b; font-size: 13px; }}
</style></head><body>
<header><h1>{html.escape(banca)}</h1><p>Feira Livre — toque nos produtos para montar sua sacola</p></header>
<div class="grid">
{chr(10).join(cards)}
</div>
<footer>
  <a class="enviar" id="enviar" href="{wa_banca}" target="_blank">Enviar minha sacola no WhatsApp</a>
  {qr}
  <p class="hint">Escaneie o QR para falar direto com a banca</p>
</footer>
<script>
  const numero = "{numero}";
  const sel = new Map();
  document.querySelectorAll('.card').forEach(c => {{
    c.addEventListener('click', () => {{
      const nome = c.dataset.nome, preco = parseFloat(c.dataset.preco);
      if (sel.has(nome)) {{ sel.delete(nome); c.classList.remove('ativo'); }}
      else {{ sel.set(nome, preco); c.classList.add('ativo'); }}
      const linhas = [], partes = [];
      let total = 0;
      sel.forEach((p, n) => {{ total += p; partes.push('1x ' + n); }});
      const msg = 'Olá! Quero:\\n' + partes.join('\\n') + '\\nTotal estimado: R$ ' + total.toFixed(2).replace('.', ',');
      document.getElementById('enviar').href = 'https://wa.me/' + numero + '?text=' + encodeURIComponent(msg);
    }});
  }});
</script>
</body></html>
"""
    saida.mkdir(parents=True, exist_ok=True)
    destino = saida / "index.html"
    destino.write_text(pagina, encoding="utf-8")
    return destino


def main() -> int:
    ap = argparse.ArgumentParser(description="FeiraLivre QR — catálogo da banca")
    ap.add_argument("--csv", default=str(HERE / "exemplo.csv"))
    ap.add_argument("--banca", default="Banca do Zé")
    ap.add_argument("--whatsapp", default="32998523628")
    ap.add_argument("--saida", default=str(HERE / "site"))
    args = ap.parse_args()

    path = Path(args.csv)
    itens = ler_csv(path) if path.exists() else DEMO
    destino = gerar(itens, args.banca, args.whatsapp, Path(args.saida))
    print(f"Catálogo gerado: {destino} ({len(itens)} produtos)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
