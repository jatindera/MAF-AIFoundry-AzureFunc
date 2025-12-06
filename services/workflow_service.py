import logging
from agent_framework import SequentialBuilder
from services.agent_provision_service import AgentProvisionService
from maf_agents.registry import WORKFLOWS
from agent_framework import ChatMessage, TextContent

logger = logging.getLogger(__name__)

class WorkflowService:
    def __init__(self):
        self.provisioner = AgentProvisionService()

    async def run_workflow(self, workflow_name: str, prompt: str):
        if workflow_name not in WORKFLOWS:
            raise ValueError(f"Unknown workflow: {workflow_name}")

        # 1️⃣ Get MAF agents
        agents = await self.provisioner.ensure_many(WORKFLOWS[workflow_name])

        # 2️⃣ Build the workflow from agents
        workflow = SequentialBuilder().participants(agents).build()

        # 3️⃣ Run workflow (non-streaming) and collect all events
        result = await workflow.run(message=prompt)

        # 4️⃣ Extract outputs (these are the data from WorkflowOutputEvent)
        outputs = result.get_outputs()
        if not outputs:
            raise RuntimeError("No output returned from workflow")

        final_output = outputs[-1]   # take the last output as the final one

        # 5️⃣ Convert output into the HTTP response shape you expect
        # Case A: output is a list of ChatMessage (most likely)
        if isinstance(final_output, list) and final_output and isinstance(final_output[0], ChatMessage):
            messages = []
            for msg in final_output:
                # role can be Role enum or a plain string
                role = getattr(msg, "author_name", None) or getattr(msg, "role", None)
                if hasattr(role, "value"):
                    role = role.value

                # collect all TextContent pieces
                text_parts = [
                    c.text for c in msg.contents
                    if isinstance(c, TextContent)
                ]
                text = "\n".join(text_parts).strip()

                messages.append({
                    "role": role or "assistant",
                    "message": text,
                })

            return messages

        # Case B: anything else → just stringify
        logger.warning(f"Unexpected workflow output type: {type(final_output)}")
        return [{
            "role": "assistant",
            "message": str(final_output),
        }]