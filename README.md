# Conversor de Imagens para PDF

Modulo unico em Python para converter uma imagem unica, uma pasta de imagens ou um documento composto por varias imagens em PDF.

## Uso

```bash
pip install -e .
conversor_pdf entrada saida.pdf
conversor_pdf ./imagens lote.pdf
conversor_pdf ./imagens lote.pdf --recursive
```

## Uso Programatico

```python
from conversor_pdf import convert_document_to_pdf, convert_documents_to_pdfs

pdf_unico = convert_document_to_pdf("pagina_1.jpg", "saida/documento.pdf")

pdf_composto = convert_document_to_pdf(
    ["pagina_1.jpg", "pagina_2.jpg"],
    "saida/documento_composto.pdf",
)

pdfs = convert_documents_to_pdfs(
    [
        "frente_rg.jpg",
        ["contrato_1.jpg", "contrato_2.jpg"],
    ],
    output_dir="saida/lote",
    output_names=["rg", "contrato"],
)
```

## Comportamento

- Aceita uma imagem unica ou uma pasta com imagens.
- Aceita uma lista de imagens para montar um documento composto.
- Gera um unico PDF com uma pagina por imagem processada.
- Mantem as imagens originais como entrada, sem crop e sem distorcao.
