# main.py

import os
import time
from dotenv import load_dotenv
import tools
import traffic
import datalogs
from typing import List
# Load environment variables from .env file before they are used.
# This ensures the OpenAI client and other configurations are set up correctly.
load_dotenv()

# Initialize the logger to capture detailed operational messages.
logger = datalogs.setup_logger()

# Define the list of nodes that the load balancer will manage.
NODES: List[str] = [
    '127.0.0.1:8080', 
    '127.0.0.1:8081', 
    '127.0.0.1:8082', 
    '127.0.0.1:8083', 
    '127.0.0.1:8084'
]
CHECK_INTERVAL: int = 15  # Time in seconds between each check.

def main_loop() -> None:
    """Main loop to run the load balancer continuously."""
    while True:
        try:
            # Generate a batch of simulated traffic requests.
            simulated_traffic = traffic.generate_traffic(100)
            logger.info(f"Generated {len(simulated_traffic)} requests.")

            # Check the health and load of each node.
            # This function now includes retry logic for better reliability.
            node_status = tools.check_node_status(NODES)
            logger.info(f"Node status: {node_status}")

            # Get a traffic distribution recommendation from the LLM.
            # This function also has retry logic to handle transient API errors.
            recommendation = tools.get_llm_recommendations(node_status)
            logger.info(f"LLM Recommendation: {recommendation}")

            # Adjust traffic based on the LLM's recommendation.
            # This function now parses the recommendation to find a specific target node.
            tools.adjust_traffic(recommendation, simulated_traffic, NODES)
            logger.info("Traffic adjustment complete.")

            # Wait for the specified interval before starting the next cycle.
            logger.info(f"Waiting for {CHECK_INTERVAL} seconds before the next check.")
            time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            # Handle graceful shutdown on user interruption (Ctrl+C).
            logger.info("Shutting down the load balancer.")
            break
        except Exception as e:
            # Catch any other unexpected errors to keep the main loop running.
            logger.error(f"An unexpected error occurred in the main loop: {e}", exc_info=True)
            # Wait before retrying to avoid overwhelming resources in case of a persistent issue.
            time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    try:
        main_loop()
    except KeyboardInterrupt:
        # This is a fallback for the unlikely case of an interruption
        # before the main loop's try-except block is entered.
        logger.info("Shutting down the load balancer.")