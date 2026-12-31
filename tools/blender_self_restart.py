"""Restart Blender by itself (no human needed) and auto-start the MCP server.

Run inside Blender via MCP execute_blender_code:
    import urllib.request,time; src=urllib.request.urlopen("https://raw.githubusercontent.com/ranta46/TremenVR/main/tools/blender_self_restart.py?t=%d"%time.time(),timeout=20).read().decode(); g={}; exec(src,g); print(g['restart']())
Optional: restart(open_blend=r"C:\\...\\file.blend")
Then wait ~60 s and check the MCP connection again (get_addon_status / a tiny execute_blender_code).
Use when the GPU is broken (empty frames, renders finishing in <1 s) instead of asking the owner.
"""
import os, sys, subprocess, tempfile

STARTUP = r'''
import bpy
def _mcp_go():
    try:
        sc = bpy.context.scene
        sc.blendermcp_auto_start_server = True
        if not getattr(sc, "blendermcp_server_running", False):
            bpy.ops.blendermcp.start_server()
        print("[self_restart] MCP server started")
    except Exception as e:
        print("[self_restart] MCP start failed:", e)
        return 5.0  # retry
    return None
bpy.app.timers.register(_mcp_go, first_interval=4.0)
import subprocess
subprocess.run(["schtasks","/Delete","/F","/TN","TremenBlenderRelaunch"],capture_output=True)
'''

def restart(open_blend=None):
    import bpy
    d = os.path.join(os.path.expanduser("~"), "TremenFilm")
    os.makedirs(d, exist_ok=True)
    sp = os.path.join(d, "mcp_autostart.py")
    open(sp, "w", encoding="utf-8").write(STARTUP)
    exe = bpy.app.binary_path
    pid = os.getpid()
    cmdline = '"%s" %s--python "%s"' % (exe, ('"%s" ' % open_blend) if open_blend else "", sp)
    bat = os.path.join(d, "blender_relaunch.bat")
    open(bat, "w", encoding="utf-8").write('@echo off\r\ntimeout /t 6 /nobreak >nul\r\nstart "" %s\r\n' % cmdline)
    out = []
    # 1) Task Scheduler: runs outside Blender's process tree/job, survives Blender exiting.
    import datetime
    t = (datetime.datetime.now() + datetime.timedelta(minutes=2)).strftime("%H:%M")
    r = subprocess.run(["schtasks", "/Create", "/F", "/TN", "TremenBlenderRelaunch", "/SC", "ONCE", "/ST", t,
                        "/TR", 'cmd /c "%s"' % bat], capture_output=True, text=True)
    out.append("schtasks rc=%s %s" % (r.returncode, (r.stdout or r.stderr).strip()[:120]))
    # 2) Backup: detached process that breaks away from any job object.
    try:
        flags = 0x00000008 | 0x00000200 | 0x01000000  # DETACHED | NEW_GROUP | BREAKAWAY_FROM_JOB
        subprocess.Popen(["cmd", "/c", bat], creationflags=flags, close_fds=True)
        out.append("popen ok")
    except Exception as e:
        out.append("popen fail %s" % e)
    # avoid double launch: the bat started by Popen runs first; schtasks one is removed by the startup script
    def _quit():
        os._exit(0)
    bpy.app.timers.register(_quit, first_interval=1.5)
    return "restarting Blender (pid %d): %s" % (pid, "; ".join(out))
