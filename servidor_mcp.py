# servidor_mcp.py
import httpx
from mcp.server.fastmcp import FastMCP

# 127.0.0.1 em vez de "localhost": no Windows, "localhost" tenta IPv6 (::1)
# primeiro e o uvicorn só escuta em IPv4 — cada chamada perdia ~2s.
API = "http://127.0.0.1:8000"
# log_level WARNING: sem logs de INFO ("Processing request...", "HTTP Request...").
# O autograder junta stderr ao stdout, e qualquer linha extra invalida o JSON.
mcp = FastMCP("tarefas-mcp", log_level="WARNING")


@mcp.tool()
def criar_tarefa(titulo: str) -> dict:
    """Cria uma tarefa na API e devolve o objeto criado."""
    resp = httpx.post(f"{API}/tarefas", json={"titulo": titulo}, timeout=10)
    resp.raise_for_status()
    return resp.json()


@mcp.tool()
def listar_tarefas() -> list:
    """Lista todas as tarefas cadastradas na API."""
    resp = httpx.get(f"{API}/tarefas", timeout=10)
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    mcp.run()  # transporte stdio por padrão
