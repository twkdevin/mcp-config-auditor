#!/usr/bin/env python3
"""Audit an MCP client config (JSON) for common local risks. Offline, stdlib only."""
import json,re,sys
SECRET=re.compile(r'(sk-[A-Za-z0-9]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)')
def walk(x,path=""):
 if isinstance(x,dict):
  for k,v in x.items(): yield from walk(v,f"{path}.{k}" if path else k)
 elif isinstance(x,list):
  for i,v in enumerate(x): yield from walk(v,f"{path}[{i}]")
 else: yield path,x
def audit(cfg):
 findings=[]
 servers=cfg.get("mcpServers") or cfg.get("servers") or {}
 if not isinstance(servers,dict) or not servers: return ["NO_SERVERS: no mcpServers object found"]
 for name,s in servers.items():
  if not isinstance(s,dict): findings.append(f"BAD_SERVER {name}"); continue
  cmd=str(s.get("command","")); args=[str(a) for a in s.get("args",[])]
  joined=" ".join([cmd]+args)
  if cmd in ("sh","bash","zsh","cmd","powershell") or "-c" in args: findings.append(f"SHELL_WRAPPER {name}: shell command expands injection surface")
  if "npx" in cmd or "npx" in args:
   pkgs=[a for a in args if not a.startswith("-")]
   if pkgs and not re.search(r'@\d+\.\d+\.\d+$',pkgs[-1]): findings.append(f"UNPINNED_NPX {name}: pin package@x.y.z")
  if any(a in ("--allow-all","--dangerously-skip-permissions","-y","--yes") for a in args): findings.append(f"AUTO_APPROVE {name}: auto-approve flag present")
  for path,val in walk(s):
   if isinstance(val,str) and SECRET.search(val): findings.append(f"PLAINTEXT_SECRET {name} at {path}: move to env/secret store")
 return findings or ["OK: no common risks found (not a security guarantee)"]
if __name__=="__main__":
 cfg=json.load(open(sys.argv[1])) if len(sys.argv)>1 else json.load(sys.stdin)
 out=audit(cfg); print("\n".join(out)); sys.exit(1 if any(not x.startswith("OK") for x in out) else 0)
