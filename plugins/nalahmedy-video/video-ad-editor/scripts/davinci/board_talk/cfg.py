# مسارات المشروع: عيّن المتغيرات، أو شغّل السكربتات من داخل مجلد مشروعك
import os
WD=(os.environ.get("NV_PROJECT") or os.getcwd()).replace("\\","/").rstrip("/")   # فيه src/ و wav/ و assets/ و fr/
SFX=(os.environ.get("NV_SFX") or WD+"/sfx_src").replace("\\","/").rstrip("/")+"/"   # مكتبة مؤثراتك
PROJECT=os.environ.get("NV_RESOLVE_PROJECT") or "Board Talk"                      # اسم مشروع دافنشي المفتوح
for d in ("src","wav","assets","fr","out"): os.makedirs(WD+"/"+d,exist_ok=True)
