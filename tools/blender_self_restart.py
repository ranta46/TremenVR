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
'''

def restart(open_blend=None):
    import bpy
    d = os.path.join(os.path.expanduser("~"), "TremenFilm")
    os.makedirs(d, exist_ok=True)
    sp = os.path.join(d, "mcp_autostart.py")
    open(sp, "w", encoding="utf-8").write(STARTUP)
    exe = bpy.app.binary_path
    pid = os.getpid()
    args = ["'%s'" % open_blend] if open_blend else []
    args += ["'--python'", "'%s'" % sp]
    ps = ("Wait-Process -Id %d -ErrorAction SilentlyContinue; Start-Sleep -Seconds 2; "
          "Start-Process -FilePath '%s' -ArgumentList %s") % (pid, exe, ",".join(args))
    flags = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                     creationflags=flags, close_fds=True)
    def _quit():
        os._exit(0)
    bpy.app.timers.register(_quit, first_interval=1.5)
    return "restarting Blender (pid %d); MCP auto-start script: %s" % (pid, sp)
