"""
Rotas legadas de UI — delegadas à API FastAPI em api/app.py.
Mantido para compatibilidade com a estrutura do contrato.
"""

from api.app import app as aplicacao_dashboard

__all__ = ["aplicacao_dashboard"]
