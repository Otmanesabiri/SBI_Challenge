import sys
import os
import logging

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.vision.recognizer import MonumentRecognizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    logger.info("Starting re-indexing of monuments...")
    try:
        # Verify dataset path
        dataset_path = "data/monuments"
        if not os.path.exists(dataset_path):
            logger.error(f"Dataset path {dataset_path} does not exist!")
            return

        # Initialize recognizer
        # This will load existing DB, but we want to force re-index.
        recognizer = MonumentRecognizer(dataset_path=dataset_path)
        
        # Force re-index
        count = recognizer.index_monuments()
        logger.info(f"Successfully re-indexed {count} monuments.")
        
        # Verify list
        logger.info(f"Monuments in DB: {list(recognizer.monument_db.keys())}")
        
    except Exception as e:
        logger.exception("Failed to re-index monuments")

if __name__ == "__main__":
    main()
