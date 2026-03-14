from django.http import JsonResponse,StreamingHttpResponse
from django.shortcuts import render

from backend.utils.checkFile import check_firestorm, check_opensim
from django.views.decorators.http import require_GET

from django.views.decorators.http import require_POST, require_GET
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt

from opensimManager import settings

import subprocess
import os
import time
import signal

def accueil(request):
    return render(request, "Accueil.html")

def installation(request):
    context = {
        "opensim_ok": check_opensim(),
        "firestorm_ok": check_firestorm(),
    }
    return render(request, "installation.html", context)



def server(request):
    return render(request,"server.html")



@require_GET
def check_installation_api(request):
    data = {
        "opensim_ok": check_opensim(),
        "firestorm_ok": check_firestorm(),
    }
    return JsonResponse(data)


# views.py
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
import subprocess
import os


@require_POST
def start_opensim(request):
    try:
        # Chemin vers ton dossier OpenSim (adapte !)
        opensim_dir = "/chemin/vers/ton/opensim/bin"
        cmd = ["mono", "OpenSim.exe"]  # ou ["./OpenSim.exe"] sur Windows sans mono

        # Option : lancer en background avec nohup ou screen/tmux
        # subprocess.Popen(["nohup", *cmd], cwd=opensim_dir, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Pour tester simple (mais bloque si pas background)
        process = subprocess.Popen(cmd, cwd=opensim_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

        return JsonResponse({
            "status": "ok",
            "message": "Démarrage lancé",
            "pid": process.pid if hasattr(process, 'pid') else None
        })
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)
    

OPENSIM_DIR     = settings.OPENSIM_BIN_PATH
LOG_FILE        = settings.OPENSIM_LOG_FILE
PID_FILE        = settings.OPENSIM_PID_FILE

# Pour Firestorm, si tu en as besoin plus tard (ex: vérif installation)
FIRESTORM_DIR   = settings.FIRESTORM_INSTALL_PATH

OPENSIM_EXE = "OpenSim.exe"

# ──────────────────────────────────────────────
# 1. Statut du serveur (GET)
# ──────────────────────────────────────────────
# @login_required
# @require_GET
# def server_status(request):
#     pid = None
#     is_running = False

#     if os.path.exists(PID_FILE):
#         try:
#             with open(PID_FILE, 'r') as f:
#                 pid = int(f.read().strip())
#             # Vérifie si le PID existe et est mono/OpenSim
#             os.kill(pid, 0)  # Envoie signal 0 → ne tue pas, juste vérifie
#             is_running = True
#         except (ValueError, OSError):
#             # PID invalide ou process mort → on nettoie
#             if os.path.exists(PID_FILE):
#                 os.remove(PID_FILE)

#     return JsonResponse({
#         "status": "running" if is_running else "stopped",
#         "pid": pid,
#     })



# @login_required
# @require_POST
# def start_server(request):
#     if os.path.exists(PID_FILE):
#         try:
#             with open(PID_FILE, 'r') as f:
#                 pid = int(f.read().strip())
#             os.kill(pid, 0)
#             return JsonResponse({"success": False, "message": "Serveur déjà en cours d'exécution"})
#         except OSError:
#             os.remove(PID_FILE)  # Nettoyage si zombie

#     try:
#         # Lance en background avec nohup pour ne pas bloquer
#         cmd = ["nohup", "mono", OPENSIM_EXE] if "mono" in OPENSIM_EXE.lower() else ["nohup", OPENSIM_EXE]
        
#         process = subprocess.Popen(
#             cmd,
#             cwd=OPENSIM_DIR,
#             stdout=open(os.devnull, 'w'),
#             stderr=open(os.devnull, 'w'),
#             preexec_fn=os.setpgrp,  # Détache du groupe
#         )

#         # Sauvegarde le PID
#         with open(PID_FILE, 'w') as f:
#             f.write(str(process.pid))

#         return JsonResponse({"success": True, "message": "Démarrage lancé", "pid": process.pid})
#     except Exception as e:
#         return JsonResponse({"success": False, "message": str(e)}, status=500)


# # ──────────────────────────────────────────────
# # 3. Arrêter le serveur (POST)
# # ──────────────────────────────────────────────

# @require_POST
# def stop_server(request):
#     if not os.path.exists(PID_FILE):
#         return JsonResponse({"success": False, "message": "Aucun serveur en cours"})

#     try:
#         with open(PID_FILE, 'r') as f:
#             pid = int(f.read().strip())

#         os.kill(pid, signal.SIGTERM)  # Demande polie d'arrêt
#         time.sleep(2)  # Attend un peu

#         # Si toujours vivant, force
#         try:
#             os.kill(pid, 0)
#             os.kill(pid, signal.SIGKILL)
#         except OSError:
#             pass  # déjà mort

#         if os.path.exists(PID_FILE):
#             os.remove(PID_FILE)

#         return JsonResponse({"success": True, "message": "Serveur arrêté"})
#     except Exception as e:
#         return JsonResponse({"success": False, "message": str(e)}, status=500)


# ──────────────────────────────────────────────
# 1. Statut du serveur (GET)
# ──────────────────────────────────────────────

@require_GET
def server_status(request):
    pid = None
    is_running = False

    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE, 'r') as f:
                pid = int(f.read().strip())
            # Vérifie si le PID existe et est mono/OpenSim
            os.kill(pid, 0)  # Envoie signal 0 → ne tue pas, juste vérifie
            is_running = True
        except (ValueError, OSError):
            # PID invalide ou process mort → on nettoie
            if os.path.exists(PID_FILE):
                os.remove(PID_FILE)

    return JsonResponse({
        "status": "running" if is_running else "stopped",
        "pid": pid,
    })


# ──────────────────────────────────────────────
# 2. Démarrer le serveur (POST)
# ──────────────────────────────────────────────



@require_POST
def start_server(request):
    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE, 'r') as f:
                pid = int(f.read().strip())
            os.kill(pid, 0)
            return JsonResponse({"success": False, "message": "Serveur déjà en cours d'exécution"})
        except OSError:
            os.remove(PID_FILE)

    try:
        opensim_exe = os.path.join(OPENSIM_DIR, "OpenSim.exe")
        cmd = [opensim_exe]  # ou ["mono", opensim_exe] si tu utilises mono

        # ── IMPORTANT : on crée une vraie console visible ──
        process = subprocess.Popen(
            cmd,
            cwd=OPENSIM_DIR,
            # Pas de redirection stdout/stderr → console apparaît
            # Flag pour nouvelle fenêtre console sur Windows
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )

        # Sauvegarde le PID
        with open(PID_FILE, 'w') as f:
            f.write(str(process.pid))

        return JsonResponse({
            "success": True,
            "message": "Démarrage lancé – console ouverte",
            "pid": process.pid
        })

    except Exception as e:
        return JsonResponse({"success": False, "message": str(e)}, status=500)
# ──────────────────────────────────────────────
# 3. Arrêter le serveur (POST)
# ──────────────────────────────────────────────


@require_POST
def stop_server(request):
    if not os.path.exists(PID_FILE):
        return JsonResponse({"success": False, "message": "Aucun serveur en cours (pas de fichier PID)"})

    try:
        with open(PID_FILE, 'r') as f:
            pid_str = f.read().strip()
            if not pid_str.isdigit():
                raise ValueError("PID invalide dans le fichier")
            pid = int(pid_str)

        # Méthode 1 : taskkill /F /PID (force kill, très fiable sur Windows)
        import subprocess
        subprocess.run(
            ["taskkill", "/F", "/PID", str(pid)],
            check=False,  # même si erreur, on continue
            capture_output=True
        )

        # Méthode 2 : on essaie aussi os.kill pour compatibilité
        try:
            os.kill(pid, signal.CTRL_BREAK_EVENT)  # plus doux sur Windows
            time.sleep(1)
            os.kill(pid, 0)  # test si encore vivant
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass  # normal si déjà mort

        # Nettoyage PID
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)

        # Vérif finale : est-ce que le process existe encore ?
        try:
            os.kill(pid, 0)
            return JsonResponse({"success": False, "message": f"Impossible de tuer le process {pid}"})
        except OSError:
            return JsonResponse({"success": True, "message": f"Serveur arrêté (PID {pid})"})

    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print("Erreur stop_server:", error_detail)  # pour voir dans la console Django
        return JsonResponse({
            "success": False,
            "message": f"Erreur lors de l'arrêt : {str(e)}"
        }, status=500)

# ──────────────────────────────────────────────
# 4. Logs en streaming (SSE) - tail -f
# ──────────────────────────────────────────────

@require_GET
def logs_stream(request):
    def event_stream():
        if not os.path.exists(LOG_FILE):
            yield "data: [ERREUR] Fichier de log introuvable : {}\n\n".format(LOG_FILE)
            return

        # On commence par les dernières 50 lignes (comme -n 50)
        try:
            with open(LOG_FILE, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                last_lines = lines[-50:]  # dernières 50 lignes
                for line in last_lines:
                    yield f"data: {line.rstrip()}\n\n"

            # Puis on suit les nouvelles lignes en live
            with open(LOG_FILE, 'r', encoding='utf-8', errors='ignore') as f:
                f.seek(0, os.SEEK_END)  # va à la fin du fichier
                while True:
                    line = f.readline()
                    if line:
                        yield f"data: {line.rstrip()}\n\n"
                    else:
                        time.sleep(0.3)  # petite pause pour ne pas surcharger le CPU
        except Exception as e:
            yield f"data: [ERREUR] Problème lecture log : {str(e)}\n\n"

    return StreamingHttpResponse(event_stream(), content_type='text/event-stream')