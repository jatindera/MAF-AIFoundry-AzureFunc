# from typing import Annotated
# from pydantic import Field
# import logging

# logger = logging.getLogger(__name__)

# # -----------------------------
# # Custom Tools (Debug Versions)
# # -----------------------------

# def sp_list_folders(
#     site_url: Annotated[str, Field(description="SharePoint site URL")],
#     list_name: Annotated[str, Field(description="SharePoint list name")],
# ) -> str:
#     logger.info("[TOOL] sp_list_folders called")
#     return "TOOL_CALLED: sp_list_folders"


# def sp_get_file(
#     site_url: Annotated[str, Field(description="SharePoint site URL")],
#     file_path: Annotated[str, Field(description="Path to the file")],
# ) -> str:
#     logger.info("[TOOL] sp_get_file called")
#     return "TOOL_CALLED: sp_get_file"


# def sp_get_latest_two_files(
#     site_url: Annotated[str, Field(description="SharePoint site URL")],
#     folder_path: Annotated[str, Field(description="Folder containing SDS files")],
# ) -> str:
#     logger.info("[TOOL] sp_get_latest_two_files called")
#     return "TOOL_CALLED: sp_get_latest_two_files"


# def parse_sds_sections(
#     pdf_bytes: Annotated[str, Field(description="Base64-encoded PDF bytes")],
# ) -> str:
#     logger.info("[TOOL] parse_sds_sections called")
#     return "TOOL_CALLED: parse_sds_sections"


# def compare_sds_sections(
#     old_sections: Annotated[str, Field(description="Old SDS JSON")],
#     new_sections: Annotated[str, Field(description="New SDS JSON")],
# ) -> str:
#     logger.info("[TOOL] compare_sds_sections called")
#     return "TOOL_CALLED: compare_sds_sections"


# def generate_excel_report(
#     comparison_result: Annotated[str, Field(description="JSON diff of all 17 sections")],
# ) -> str:
#     logger.info("[TOOL] generate_excel_report called")
#     return "TOOL_CALLED: generate_excel_report"


# #############
# from agent_framework import AIFunction
# from typing import Annotated


# # Define a function to be wrapped
# async def get_current_weather(location: Annotated[str, "The city name"]) -> str:
#     # In real implementation, this would call a weather API
#     logger.info("[TOOL] gget_current_weather called")
#     return f"Current weather in {location}: 72°F and sunny"


# # AIFunction has INJECTABLE = {"func"}
# function_data = {
#     "type": "ai_function",
#     "name": "get_weather",
#     "description": "Get current weather for a location",
#     # func is excluded from serialization
# }

# # Inject the actual function implementation during deserialization
# dependencies = {"ai_function": {"func": get_current_weather}}

# # Reconstruct the AIFunction with the callable injected
# weather_func = AIFunction.from_dict(function_data, dependencies=dependencies)
# # The function is now callable and ready for agent use

##############################################################

from agent_framework import AIFunction
from typing import Annotated
import logging

logger = logging.getLogger(__name__)

async def get_current_weather(
    location: Annotated[str, "City name"]
) -> str:
    logger.info("[TOOL EXECUTED] get_current_weather")
    return f"Weather in {location}: Sunny, 25°C"

weather_tool = AIFunction(
    name="get_weather",
    description="Get current weather for a city",
    func=get_current_weather,
)
