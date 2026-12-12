# MCP server: lets Claude ask for orbit data and passes over Denver.

from mcp.server.mcpserver import MCPServer

from orbit import get_tle
from passes import next_passes as find_passes

server = MCPServer("ground-control")


# Claude reads each tool's docstring to decide when and how to use it
@server.tool()
def get_orbit(catnr: int) -> str:
    """Get the latest orbit data (TLE) for a satellite by its NORAD catalog number.
    The ISS is 25544. Hubble is 20580."""
    return get_tle(catnr)


@server.tool()
def next_passes(catnr: int, hours: int = 24) -> str:
    """List when a satellite rises, peaks, and sets over Denver, CO in the next few hours.
    Times are Denver local time. Height is degrees above the horizon (90 is straight up).
    Direction is a compass bearing (0 north, 90 east, 180 south, 270 west)."""
    lines = find_passes(catnr, hours)
    if not lines:
        return f"No passes above 10 degrees in the next {hours} hours."
    return "\n".join(lines)


if __name__ == "__main__":
    server.run()   # talks to Claude over stdin/stdout