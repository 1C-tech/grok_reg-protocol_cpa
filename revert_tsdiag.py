p = "/opt/grok_reg-protocol_cpa/grok_register_ttk.py"
s = open(p, encoding="utf-8").read()

# 1. 移除 clash_api_url_for_proxy 里的 DBG-PROXY 调试打印（含其 import sys as _sys）
lines = s.split("\n")
out = []
skip_next = False
for i, line in enumerate(lines):
    if "import sys as _sys" in line and "_sys.stderr" not in line:
        if i + 1 < len(lines) and "[DBG-PROXY]" in lines[i + 1]:
            skip_next = True
            continue
    if skip_next:
        skip_next = False
        continue
    if "[DBG-PROXY]" in line:
        continue
    out.append(line)
s = "\n".join(out)

# 2. 移除 _ts_diag 函数定义
import re
new_s, n = re.subn(
    r"\ndef _ts_diag\(page, tag\):.*?\n\ndef getTurnstileToken\(",
    "\ndef getTurnstileToken(",
    s,
    flags=re.S,
)
assert n == 1, f"_ts_diag func removal count={n}"
s = new_s

# 3. 移除两处调用
assert '                _ts_diag(page, "wait1")' in s
s = s.replace('                _ts_diag(page, "wait1")\n', "", 1)
assert '    _ts_diag(page, "final")' in s
s = s.replace('    _ts_diag(page, "final")\n', "", 1)

open(p, "w", encoding="utf-8").write(s)

# 4. 编译校验
import py_compile
py_compile.compile(p, doraise=True)
print("REVERTED + COMPILE_OK")

# 5. 清理临时文件
import os
for f in ["patch_tsdiag.py", "start_run3.sh", "start_run4.sh"]:
    fp = "/opt/grok_reg-protocol_cpa/" + f
    if os.path.exists(fp):
        os.remove(fp)
        print("removed", fp)
import shutil
if os.path.isdir("/tmp/tsdiag"):
    shutil.rmtree("/tmp/tsdiag")
    print("removed /tmp/tsdiag")
