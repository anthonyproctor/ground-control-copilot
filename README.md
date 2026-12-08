# Ground Control Copilot

A Claude-powered assistant for satellite operations. Ask it a plain question like "when does the ISS pass over Denver tonight?" and it answers from live orbit data instead of guessing.

## How it works

The project is an MCP (Model Context Protocol) server. It gives Claude a small set of tools, such as looking up a satellite's current orbit or finding its next passes over a location. Claude decides when to call a tool, and this code does the work: it pulls orbit data from CelesTrak and runs the pass calculations with Skyfield.

## Status

In progress, week 1 of a 10 week build. Planned next: the orbit and pass tools, a searchable library of NASA operations documents, read-only guardrails with human approval, an evaluation set, and deployment on AWS with Terraform.

## Built with

Python 3.12, uv, the MCP Python SDK, Skyfield, and httpx.
