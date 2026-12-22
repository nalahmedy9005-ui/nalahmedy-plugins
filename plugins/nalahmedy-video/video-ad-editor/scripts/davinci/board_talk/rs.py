import os,sys
os.environ["RESOLVE_SCRIPT_API"]=r"C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting"
os.environ["RESOLVE_SCRIPT_LIB"]=r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fusionscript.dll"
sys.path.append(os.environ["RESOLVE_SCRIPT_API"]+r"\Modules")
import DaVinciResolveScript as dvr
sys.stdout.reconfigure(encoding="utf-8")
resolve=dvr.scriptapp("Resolve"); pm=resolve.GetProjectManager() if resolve else None
