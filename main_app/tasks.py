from celery import shared_task

from main_app.services.export_service import ExportService

@shared_task
def load_data_to_csv(file_name, data):
    export_service = ExportService()
    export_service.export_player_levels_to_csv(file_name, data)
