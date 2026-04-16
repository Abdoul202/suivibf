"""API routes."""

from app.routes.auth import router as auth_router
from app.routes.patients import router as patients_router
from app.routes.rendezvous import router as rendezvous_router
from app.routes.alertes import router as alertes_router
from app.routes.messages import router as messages_router
from app.routes.rappels import router as rappels_router
from app.routes.questionnaires import router as questionnaires_router
from app.routes.modeles import router as modeles_router
from app.routes.notations import router as notations_router
from app.routes.campagnes import router as campagnes_router
from app.routes.stats import router as stats_router
from app.routes.etablissements import router as etablissements_router
from app.routes.medecins import router as medecins_router
from app.routes.risque import router as risque_router
from app.routes.statistiques import router as statistiques_router
from app.routes.export import router as export_router
from app.routes.qrcode import router as qrcode_router
from app.routes.transfert import router as transfert_router
from app.routes.websocket import router as websocket_router

all_routers = [
    auth_router,
    patients_router,
    rendezvous_router,
    alertes_router,
    messages_router,
    rappels_router,
    questionnaires_router,
    modeles_router,
    notations_router,
    campagnes_router,
    stats_router,
    etablissements_router,
    medecins_router,
    risque_router,
    statistiques_router,
    export_router,
    qrcode_router,
    transfert_router,
    websocket_router,
]
