"""Сводный реестр обработчиков: '<server>.<tool>' -> handler."""

from odin_mcp.application import (
    tools_city,
    tools_env,
    tools_geo,
    tools_knowledge,
    tools_noise,
    tools_route,
    tools_text,
    tools_view,
)
from odin_mcp.application.ports import Handler

HANDLERS: dict[str, Handler] = {
    **tools_geo.TOOLS,
    **tools_route.TOOLS,
    **tools_view.TOOLS,
    **tools_noise.TOOLS,
    **tools_env.TOOLS,
    **tools_city.TOOLS,
    **tools_knowledge.TOOLS,
    **tools_text.TOOLS,
}
