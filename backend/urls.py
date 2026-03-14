
from django.urls import path
from .views import *


urlpatterns = [
    path('', accueil, name='home'),
    path('installation', installation, name='installation'),
    path('serveur', server, name='serveur'),
    path('api/check-installation/', check_installation_api, name='check_installation_api'),
    # urls.py
    path('start-opensim/', start_opensim, name='start_opensim'),
    path('api/server-status/', server_status, name='server_status'),
    path('api/start-server/', start_server, name='start_server'),
    path('api/stop-server/', stop_server, name='stop_server'),
    path('api/logs-stream/', logs_stream, name='logs_stream'),
   




  

    
]
