# Agente Orquestador de Onboarding Digital Bancario

Comparto la implementación de un orquestador con el endpoint (`POST /api/v1/onboarding/start`)

## LLM en Azure AI Foundry
Se configuró una instancia de **Azure AI Foundry** para consumir el modelo de lenguaje (LLM) desde el agente encargado de redactar la respuesta al cliente

## Estructura del proyecto
- `main.py`: endpoint de la API (`POST /api/v1/onboarding/start`).
- `graph.py`: orquestador en LangGraph con el estado compartido, rutas condicionales y mitigación.
- `identity_agent.py`: agente encargado de verificar la identidad del prospecto.
- `risk_agent.py`: agente que consulta listas de riesgo y cumplimiento.
- `documentation_agent.py`: agente que valida políticas del producto y arma los documentos requeridos.
- `response_agent.py`: agente que redacta la respuesta final al cliente usando el LLM de Azure AI Foundry.
- `tools.py`: herramientas simuladas, políticas del banco y control de permisos por agente.
- `schemas.py`: contratos de entrada y salida en Pydantic.
- `requirements.txt`: dependencias del proyecto.

## Instalación y ejecución
Se debe realizar la instalación con el siguiente comando:
   '''bash
   pip install -r requirements.txt
   uvicorn main:app --reload'''

Salida exitosa
![alt text](image.png)