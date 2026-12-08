from src.notification.notify import firebase_init_app, send_notification_to_admin

firebase_init_app()

send_notification_to_admin(
    "Test de Notif",
    "Son utilisation principale permet aux designers de se concentrer sur la structure et la typographie avant la rédaction du contenu final, évitant ainsi que la lecture du texte ne perturbe l'évaluation esthétique de la mise en page.",
)
