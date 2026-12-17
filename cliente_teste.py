# cliente_teste.py
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Mesmo interpretador deste script e caminho absoluto do server:
# funciona de qualquer diretório e com qualquer "python" no PATH.
SERVIDOR = Path(__file__).resolve().parent / "servidor_mcp.py"


def extrair(resultado):
    """Converte o resultado de call_tool no valor Python devolvido pela tool."""
    if resultado.isError:
        texto = " ".join(getattr(c, "text", "") for c in resultado.content)
        raise RuntimeError(f"tool falhou: {texto}")

    # SDKs recentes trazem o retorno em structuredContent; FastMCP embrulha
    # retornos que não são dict (ex.: list) em {"result": ...}.
    estruturado = getattr(resultado, "structuredContent", None)
    if estruturado is not None:
        if set(estruturado) == {"result"}:
            return estruturado["result"]
        return estruturado

    # Fallback: cada item do conteúdo é um JSON em texto (listas podem vir
    # com um item por elemento).
    valores = [json.loads(c.text) for c in resultado.content if hasattr(c, "text")]
    if len(valores) == 1:
        return valores[0]
    return valores


async def main() -> dict:
    params = StdioServerParameters(command=sys.executable, args=[str(SERVIDOR)])
    # O stderr do server é descartado: o autograder junta stderr ao stdout deste
    # script, e o envelope JSON precisa ser a única coisa na saída.
    with open(os.devnull, "w") as descarte:
        async with stdio_client(params, errlog=descarte) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()

                tools = await session.list_tools()
                nomes = [t.name for t in tools.tools]

                criar = await session.call_tool("criar_tarefa", {"titulo": "tarefa via mcp"})
                listar = await session.call_tool("listar_tarefas", {})

                criar_resultado = extrair(criar)
                listar_resultado = extrair(listar)
                if not isinstance(listar_resultado, list):
                    listar_resultado = [listar_resultado]

                return {
                    "tools": nomes,
                    "criar_resultado": criar_resultado,
                    "listar_resultado": listar_resultado,
                }


if __name__ == "__main__":
    try:
        envelope = asyncio.run(main())
    except Exception as erro:  # mensagem curta no stderr; stdout fica limpo
        print(f"erro: {erro} (a API do 4.1 está no ar em localhost:8000?)", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(envelope, ensure_ascii=False))
