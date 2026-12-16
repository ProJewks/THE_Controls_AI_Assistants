"""Build a tiny Ignition project zip that holds only the three WebDev endpoints used by this MCP server.

    python build_webdev_project.py [--title "Claude API"] [--out webdev_project.zip]

The zip contains GatewayAPI/tags, GatewayAPI/tagConfig and GatewayAPI/alarms, each with only `doPost` enabled,
generated from the *_body.py files next to this script (they are the single source of truth).

Import it as its OWN project (gateway web page > Config > Projects > Import, or
`POST /data/api/v1/projects/import/<name>`), then point the connector at it, for example project `ClaudeAPI`:
    IGNITION_MCP_WEBDEV_TAG_ENDPOINT=ClaudeAPI/GatewayAPI/tags
    IGNITION_MCP_WEBDEV_TAG_CONFIG_ENDPOINT=ClaudeAPI/GatewayAPI/tagConfig
    IGNITION_MCP_WEBDEV_ALARM_ENDPOINT=ClaudeAPI/GatewayAPI/alarms

The resources have no authentication of their own, so keep this project on a development gateway and never
import it to production. Imported resources are unsigned; Ignition 8.3.11 accepted them.
"""
import argparse
import json
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
METHODS = ["doGet", "doPost", "doPut", "doDelete", "doHead", "doOptions", "doTrace", "doPatch"]
RESOURCES = ["tags", "tagConfig", "alarms"]


def method_config():
    cfg = {"resource-type": "python-resource"}
    for m in METHODS:
        cfg[m] = {"enabled": m == "doPost", "max-retry-attempts": 3, "require-auth": False,
                  "require-https": False, "required-roles": "", "user-source": ""}
    return cfg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", default="Claude API (dev gateway only)")
    ap.add_argument("--out", default=os.path.join(HERE, "webdev_project.zip"))
    args = ap.parse_args()
    with zipfile.ZipFile(args.out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("project.json", json.dumps({
            "title": args.title, "description": "WebDev endpoints for the Ignition MCP server. Never import to production.",
            "enabled": True, "inheritable": False, "parent": ""}, indent=2))
        for name in RESOURCES:
            with open(os.path.join(HERE, f"{name}_body.py"), encoding="utf-8") as f:
                body = f.read().rstrip("\n") + "\n"
            base = f"com.inductiveautomation.webdev/resources/GatewayAPI/{name}/"
            z.writestr(base + "resource.json", json.dumps({
                "scope": "G", "version": 1, "restricted": False, "overridable": True,
                "files": ["config.json"] + [m + ".py" for m in METHODS], "attributes": {}}, indent=2))
            z.writestr(base + "config.json", json.dumps(method_config(), indent=2))
            for m in METHODS:
                z.writestr(base + m + ".py", f"def {m}(request, session):\n" + (body if m == "doPost" else "    pass\n"))
    print("wrote", args.out)


if __name__ == "__main__":
    main()
