import os

import uvicorn
from odin_common.logging import setup_logging
from odin_common.settings import CommonSettings

from odin_mcp.bootstrap import build


def main() -> None:
    setup_logging("mcp-tools", CommonSettings().log_level)
    uvicorn.run(build(), host="0.0.0.0", port=int(os.environ.get("MCP_PORT", "8100")), log_config=None)


if __name__ == "__main__":
    main()
