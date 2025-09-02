import logging
import os

def create_application_logs(log_file="application.log"):
    """
    Sets up logging to both console and file.
    """
    os.makedirs("logs", exist_ok=True)
    log_path = os.path.join("logs", log_file)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(log_path),
            logging.StreamHandler()
        ]
    )
    logging.info("Logging initialized.")
