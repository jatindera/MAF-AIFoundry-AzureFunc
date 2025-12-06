from . import workflow_names

AGENT_DEFINITIONS = {
    "writer": "Given a topic you write thrilling story",
    "reviewer": "You are a thoughtful reviewer and provies feedback on the story created by writer agent",
}

WORKFLOWS = {
    workflow_names.COPY_REVIEW: ["writer", "reviewer"],
}
