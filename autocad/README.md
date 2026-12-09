# AutoCAD MCP

MCP server that drives a running AutoCAD instance through COM automation (`pywin32`), so an AI assistant can open, draw in, and save drawings.

**Windows only. AutoCAD must be installed and running.**

## Tools
Drawing lifecycle (`new_drawing`, `open_drawing`, `save_drawing`, `save_drawing_as`, `close_drawing`, `list_open_drawings`), geometry (`draw_line`, `draw_polyline`, `draw_rectangle`, `draw_circle`, `draw_arc`, `add_text`, `add_mtext`), layers and blocks (`create_layer`, `set_current_layer`, `list_layers`, `insert_block`, `list_blocks`), entity management (`list_entities`, `get_entity`, `move_entity`, `delete_entity`), view (`zoom_extents`), and escape hatches (`run_command`, `run_autolisp`), plus `autocad_status`.

## Plotting rule
This server has no plot tool, but `run_command` and `run_autolisp` can plot. Always batch plot: use PUBLISH with a DSD file, a Sheet Set publish, or a single multi-sheet PDF. Never produce one PDF per sheet and never loop `-PLOT` once per layout. Turn off "Open in viewer when done" and background plotting so a batch never auto-opens dozens of PDFs at once (the PDF viewer has an open-file limit). The same applies to any code or script built on this server to produce PDFs.

## Install
```powershell
cd autocad
python -m venv .venv
.venv\Scripts\pip install -e .
```

## Register with Claude Code
```json
{
  "mcpServers": {
    "autocad": {
      "type": "stdio",
      "command": "C:\path\to\autocad\.venv\Scripts\python.exe",
      "args": ["-m", "autocad_mcp.server"]
    }
  }
}
```
