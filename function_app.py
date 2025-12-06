import azure.functions as func
from services.agent_service import AgentService
import logging, json
from services.workflow_service import WorkflowService
from maf_agents import workflow_names
from db.session import init_db

app = func.FunctionApp()

init_db()
workflow_service = WorkflowService()

@app.route(route="MyHttpTrigger", auth_level=func.AuthLevel.FUNCTION)
async def MyHttpTrigger(req: func.HttpRequest) -> func.HttpResponse:

    workflow_name = workflow_names.COPY_REVIEW
    prompt = "Futuristic AI"

    if not workflow_name or not prompt:
        return func.HttpResponse(
            json.dumps({"error": "workflow & prompt required"}),
            status_code=400,
            mimetype="application/json"
        )

    result = await workflow_service.run_workflow(workflow_name, prompt)

    return func.HttpResponse(
        json.dumps({"history": result}, ensure_ascii=False, indent=2),
        status_code=200,
        mimetype="application/json"
    )