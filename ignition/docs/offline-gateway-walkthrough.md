# Offline / development gateway walkthrough

How to get Claude (this MCP server) working against a **development copy** of an Ignition 8.3 gateway that was
restored from a production backup, so you can change tags and alarms offline and move the result to production later.
Verified end to end on Ignition 8.3.11 (2026-12-16).

> Everything here is for a **dev gateway**. The WebDev endpoints have no authentication of their own, and the API key
> you create is broad. Do not reproduce this setup on a production gateway.

## What a restore does to the setup
Restoring a `.gwbk` replaces all gateway configuration. Afterwards you must redo three things: the **API key and its
security level**, the **WebDev endpoints**, and anything you created offline that was not in the backup. Tags, tag types,
projects, devices and users come back from the backup.

A gateway cannot restore a backup from a **newer** version (the error reads "cannot be restored in this version"). Upgrade
the dev gateway to the same or a newer version than the backup, then restore.

## 1. API key
The server sends the key in the `X-Ignition-API-Token` header. The value is `KeyName:secret`, the key name, a colon, then
the secret.

1. Gateway web page, **Config > Security > Security Levels**: create a level for the key (for example `API_Admin`).
   If the child boxes are greyed out, untick **Authenticated** first.
2. Create the key under the API Keys page (collection `local`), assign that security level, and untick
   **Require secure connections** if the gateway is plain `http` on localhost. Copy the secret when it is shown.
3. Put it in `.env`: `IGNITION_MCP_IGNITION_API_KEY=KeyName:secret` and set `IGNITION_MCP_IGNITION_GATEWAY_URL`.
4. **Restart the MCP server (restart the client).** The key is read only at startup.
5. Test with `get_gateway_info` and `list_projects`.

| Response | Meaning |
|---|---|
| 401 | The key is not recognised: wrong format (missing `KeyName:`), restore wiped it, or the server was not restarted |
| 403 | The key is recognised but its security level does not allow the call |

## 2. WebDev endpoints
Several tools (`read_tags`, `get_tag_config`, `create_tags`, `edit_tags`, `delete_tags`, UDT and alarm tools) need three
small gateway scripts. Two ways to install them:

**A. Import a ready-made project (fastest).**
```bash
python webdev/build_webdev_project.py --out webdev_project.zip
```
Import `webdev_project.zip` as its own project (gateway web page: Config > Projects > Import, or
`POST /data/api/v1/projects/import/ClaudeAPI?overwrite=false` with the zip as the body and your key header). Then set
```
IGNITION_MCP_WEBDEV_TAG_ENDPOINT=ClaudeAPI/GatewayAPI/tags
IGNITION_MCP_WEBDEV_TAG_CONFIG_ENDPOINT=ClaudeAPI/GatewayAPI/tagConfig
IGNITION_MCP_WEBDEV_ALARM_ENDPOINT=ClaudeAPI/GatewayAPI/alarms
```
and restart the server. Using a **separate project** keeps the unauthenticated endpoints out of the project you later
export to production.

**B. Paste in Designer.** Create the three Python resources under `GatewayAPI`, set the HTTP method to `doPost` for each,
and paste `webdev/tags_body.py`, `tagConfig_body.py` and `alarms_body.py` (they already carry the 4-space indent; line 1
`def doPost(request, session):` is locked by the editor). Save.

Test: `get_tag_config` on any tag returns its definition. `read_tags` on a tag bound to a device returns
`Bad_NodeIdUnknown` offline because there is no PLC, which is expected.

## 3. Creating and editing tags
`create_tags` / `edit_tags` call `system.tag.configure` against the provider root, so **nest tags in folders inside the
payload**. A `path` key on a tag is not a location. To add tags to an existing folder, send the folder with only the new
children and use merge (`edit_tags`):
```json
[{"name": "Alarms", "tagType": "Folder", "tags": [ {"name": "Alarm_1", "tagType": "AtomicTag", "dataType": "Int4"} ]}]
```
Never use overwrite on a folder: it replaces the folder and its children.

### Alarms from a PLC BOOL array
Ignition's Logix driver reads a `BOOL[]` as `DINT` words, so bit `n` is `Tag[n // 32].(n % 32)`. One alarm tag per bit:
```json
{"name": "Alarms_PLC_165", "tagType": "AtomicTag", "dataType": "Int4", "valueSource": "opc",
 "opcServer": "Ignition OPC UA Server", "opcItemPath": "ns=1;s=[Device]ALARMS[5].5", "enabled": true,
 "alarms": [{"name": "Fire Alarm", "label": "message text", "setpointA": 1, "priority": "Critical"}]}
```
The default alarm mode is "Equal", so `setpointA: 1` trips when the bit is 1. Mirror an existing alarm in your gateway
(`get_tag_config`) so the new ones use the same shape.

## 4. Verify
- Read a few tags back with `get_tag_config`.
- To check a restore is complete, flatten the gateway's tag tree (`getUDTDefinition` on `[default]`) and compare tag paths
  with the `tag-definition` files inside the `.gwbk` (a zip). Extras on the gateway are normal (expanded UDT members).

## 5. Moving offline changes to production
- Move only what changed: export those tags as JSON from Designer and import them on production. When importing into
  an existing folder choose **Ignore** or **Merge**, never **Overwrite**.
- Never import the WebDev project, the API key or the security levels to production.
- Production alarms only trip once the controller program that sets the bits is loaded.
- Dev gateway licensing: trial mode expires after a couple of hours of uptime and must be reset.
