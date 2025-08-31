import os
import csv
from typing import List, Tuple, Iterator

from main_app.core.logger import get_logger


class ExportService:
    """
    Service for exporting player level data to CSV format.
    """

    def __init__(self):
        """
        Initializes the export service with a logger.
        """
        self.logger = get_logger(__name__)

    def export_player_levels_to_csv(
            self,
            file_name: str,
            player_level_data: List[Tuple]
    ) -> bool:
        """
        Exports player level data to a CSV file.

        Args:
            file_name (str): Name of the output CSV file.
            player_level_data (List[Tuple]): List of player level data tuples.

        Returns:
            bool: True if export was successful, False otherwise.

        Raises:
            FileExistsError: If the file already exists.
            Exception: Any other errors during file creation.
        """
        root_dir = os.path.abspath(os.path.dirname(__file__))
        file_path = os.path.join(root_dir, file_name)

        if os.path.exists(file_path):
            raise FileExistsError(f"File {file_name} already exists in the root directory")

        headers = [
            'player_id',
            'level_name',
            'is_completed',
            'prize_id',
            'received_date'
        ]

        try:
            data_iterator: Iterator[Tuple] = iter(player_level_data)
            with open(file_path, mode='w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(headers)
                for row in data_iterator:
                    writer.writerow([
                        row[0],
                        row[1],
                        row[2],
                        row[3],
                        row[4]
                    ])
            self.logger.info(f"File successfully created: {file_path}")
            return True
        except Exception as e:
            self.logger.error(f"Error occurred while creating the file: {str(e)}")
            raise
