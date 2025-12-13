import azure.functions as func
import logging
import json

from services.workflow_service import WorkflowService
from maf_agents import workflow_names
from db.session import init_db

app = func.FunctionApp()

# Initialize DB
init_db()

workflow_service = WorkflowService()


@app.route(route="MyHttpTrigger", auth_level=func.AuthLevel.FUNCTION)
async def MyHttpTrigger(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("SDS_COMPARE workflow invoked.")

    # ----------------------------
    # Read input JSON
    # ----------------------------
    try:
        body = req.get_json()
    except Exception:
        body = {}

    prompt = body.get("prompt") or "Get the weather of New Delhi"

    # ----------------------------
    # Workflow Name (HARDCODED)
    # ----------------------------
    workflow_name = workflow_names.SDS_COMPARE

    # ----------------------------
    # Execute SDS Workflow
    # ----------------------------
    try:
        result = await workflow_service.run_workflow(workflow_name, prompt)
    except Exception as e:
        logging.exception("SDS workflow execution failed.")
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json",
        )

    # ----------------------------
    # Return Output
    # ----------------------------
    return func.HttpResponse(
        json.dumps({"history": result}, ensure_ascii=False, indent=2),
        status_code=200,
        mimetype="application/json",
    )
