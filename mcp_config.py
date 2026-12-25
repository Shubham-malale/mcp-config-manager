"""Offline inventory, validation and conflict-safe merge for MCP JSON profiles."""
import argparse
import json
import sys
from urllib.parse import urlsplit
from pathlib import Path


def unique(pairs):
    out = {}
    for key, val in pairs:
        if key in out:
            raise ValueError("Duplicate JSON property")
        out[key] = val
    return out


def reject(_):
    raise ValueError("Invalid JSON number")


def parse(text):
    obj = json.loads(text, object_pairs_hook=unique, parse_constant=reject)
    if not isinstance(obj,dict) or ("servers" in obj)==("mcpServers" in obj):
        raise ValueError("Provide exactly one of servers or mcpServers")
    root = "servers" if "servers" in obj else "mcpServers"
    if not isinstance(obj[root],dict):
        raise ValueError("Expected a server object")
    return obj,root


def inspect(obj,root):
    problems,inventory=[],[]
    for i,(name,server) in enumerate(obj[root].items(),1):
        def issue(message):
            problems.append(f"Entry {i}: {message}")
        if not name.strip() or not isinstance(server,dict):
            issue("Invalid name or server")
            continue
        kind=server.get("type","stdio" if "command" in server else "http")
        if kind not in ("stdio","http","sse"):
            issue("Unsupported transport")
            continue
        inventory.append({"entry":i,"transport":kind})
        if kind=="stdio":
            if "url" in server or not isinstance(server.get("command"),str) or not server["command"].strip():
                issue("Expected command without url")
            args=server.get("args",[])
            if not isinstance(args,list) or not all(isinstance(x,str) for x in args):
                issue("Expected string arguments")
        else:
            try:
                url=server.get("url")
                if not isinstance(url,str) or any(c.isspace() for c in url) or "command" in server:
                    raise ValueError
                u=urlsplit(url)
                if not u.hostname or u.username is not None or u.password is not None or u.scheme not in ("https","http") or u.port==0:
                    raise ValueError
                if u.scheme=="http" and u.hostname not in ("localhost","127.0.0.1","::1"):
                    issue("Review non-local HTTP")
                if u.query:
                    issue("Review URL query for credentials")
            except ValueError:
                issue("Invalid HTTP URL or conflicting command")
        for key in ("env","headers"):
            values=server.get(key,{})
            if not isinstance(values,dict) or not all(isinstance(v,str) for v in values.values()):
                issue("Expected a string map for "+key)
            elif any(v and not (v.startswith(chr(36)+"{") and v.endswith("}")) for v in values.values()):
                issue("Review literal values in "+key)
    return {"servers":inventory,"findings":problems}


def merge(profiles):
    first,root=profiles[0]
    result={**first,root:dict(first[root])}
    for obj,key in profiles[1:]:
        if key!=root or set(obj)!={root}:
            raise ValueError("Use matching profiles with server-only overlays")
        if result[root].keys() & obj[key].keys():
            raise ValueError("Server name conflict. Rename explicitly before merging")
        result[root].update(obj[key])
    return result,root


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("files",nargs="+")
    cli.add_argument("--write-new",help="Save reviewed configurations to a new private file")
    args=cli.parse_args()
    try:
        obj,key=merge([parse(Path(f).read_text(encoding="utf-8-sig")) for f in args.files])
        report=inspect(obj,key)
        print(json.dumps(report,indent=2))
        if report["findings"]:
            sys.exit(1)
        if args.write_new:
            import os
            with os.fdopen(os.open(args.write_new,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),"w",encoding="utf8") as fh:
                json.dump(obj,fh,indent=2)
    except (OSError,ValueError,RecursionError) as err:
        cli.error("File operation failed; check input and choose an unused output path" if isinstance(err,OSError) else str(err))
