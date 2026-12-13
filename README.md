# Ground Control Copilot

A Claude-powered assistant for satellite operations. Ask it a plain question like "when can I see the ISS from Denver tonight?" and it answers from live orbit data instead of guessing.

## What it does today

The project is an MCP (Model Context Protocol) server with two tools:

| Tool | What it does |
|---|---|
| `get_orbit(catnr)` | Returns the latest orbit data (a TLE) for any satellite by its NORAD catalog number. The ISS is 25544, Hubble is 20580. |
| `next_passes(catnr, hours=24)` | Lists when a satellite rises, peaks and sets over Denver, CO, in local time, with its height above the horizon and compass direction. |

Claude reads each tool's description, decides when a question needs live data, and calls the tool. The code does the work.

**Example.** Asked "When can I see the ISS from Denver tonight?", Claude called `next_passes` on its own and answered:

> The next pass is tomorrow morning, before dawn. Sunday, Dec 13: rises in the southwest at 5:33 AM, highest point 46° above the horizon at 5:36 AM, sets in the east northeast at 5:39 AM. This is the only pass worth getting up for.

It filtered six raw passes down to the one worth watching and explained why the others (daylight, sunrise) wouldn't work.

## How it works

1. **Orbit data.** `orbit.py` pulls the current TLE from [CelesTrak](https://celestrak.org) and saves a copy for 2 hours. CelesTrak updates about every 2 hours and throttles repeat requests, so the cache keeps the tool fast and polite.
2. **Pass prediction.** `passes.py` uses [Skyfield](https://rhodesmill.org/skyfield/) to find every rise, peak and set above 10° over Denver (39.74 N, 104.99 W, 1,609 m). Predictions were checked against NASA's Spot the Station and matched to the minute.
3. **MCP server.** `server.py` wraps both functions as tools using the MCP Python SDK. It talks to Claude over stdin and stdout, so status messages go to stderr to keep the protocol clean.

## What testing found

I connected the server to Claude Code and asked three questions: ISS passes tonight, how old the orbit data was, and whether Hubble passes in the next 24 hours. All three times Claude chose the right tool without being told. The tests also showed three gaps:

- **Visibility.** The tool gives pass times but not whether the satellite is sunlit while the sky is dark, which is what decides if you can actually see it. Claude noticed and said it was guessing.
- **Data age.** The tools don't report how old the orbit data is, so Claude ran a shell command on its own to read the cache file's date. Helpful here, but it shows the model will reach outside the server to fill a gap, which is why guardrails are on the roadmap.
- **Ungrounded detail.** For Hubble, the tool's facts were right, but Claude added that the Front Range foothills could block a view to the south. The foothills are west of Denver. The tool was right and the model's add-on wasn't, which is what the evaluation set is meant to catch.

## Roadmap

10 week build, week 1 complete.

- **Weeks 1 to 2:** orbit tools, plus the visibility filter and data age found in testing
- **Weeks 3 to 4:** a searchable library of NASA operations documents that Claude can quote
- **Weeks 5 to 6:** read-only guardrails with human approval, and a 50 question evaluation set
- **Weeks 7 to 8:** deployment on AWS with Terraform
- **Weeks 9 to 10:** demo and write-up

## Run it

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

```bash
# predict ISS passes over Denver
uv run passes.py

# try the tools in the MCP Inspector
npx @modelcontextprotocol/inspector uv run server.py

# connect it to Claude Code
claude mcp add ground-control -- uv --directory /path/to/ground-control-copilot run server.py
```

## Built with

Python 3.12, uv, the MCP Python SDK, Skyfield and httpx. Orbit data from CelesTrak.
