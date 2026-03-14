import os
import shutil
from django.conf import settings

def check_opensim():
    # Vérifie le chemin configuré
    if hasattr(settings, "OPENSIM_PATH") and os.path.exists(settings.OPENSIM_PATH):
        return True

    # Cherche dans le PATH
    opensim = shutil.which("OpenSim.exe")  # sous Windows
    if opensim:
        return True

    return False


def check_firestorm():
    if hasattr(settings, "FIRESTORM_PATH") and os.path.exists(settings.FIRESTORM_PATH):
        return True

    firestorm = shutil.which("FirestormOS-Releasex64.exe")
    if firestorm:
        return True

    return False
