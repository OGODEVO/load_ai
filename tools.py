# tools.py

from dotenv import load_dotenv
import os
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from typing import List, Dict, Any, Optional
import requests
import time
import json
import logging
import random

load_dotenv()

# Setup logger for this module.
logger = logging.getLogger(__name__)

def check_node_status(nodes: List[str]) -> Dict[str, Any]:
    """
    Checks the status of each node with retry logic to handle transient network issues.

    Args:
        nodes: A list of node URLs (e.g., '127.0.0.1:8080') to check.

    Returns:
        A dictionary mapping each node to its status, which can be its load,
        'offline' if unreachable, or 'error' if the response is malformed.
    """
    status: Dict[str, Any] = {}
    for node in nodes:
        # Retry logic to make the node check more resilient to temporary failures.
        retries = 3
        backoff_factor = 0.5
        for i in range(retries):
            try:
                # Set a timeout for the request to avoid waiting indefinitely.
                response = requests.get(f'http://{node}/load', timeout=5)
                response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)
                data = response.json()
                status[node] = data.get('load', float('inf'))
                # Log a warning if the 'load' key is missing from the response.
                if 'load' not in data:
                    logger.warning(f"Node {node} response did not contain 'load' key.")
                break  # If the request was successful, exit the retry loop.
            except requests.exceptions.Timeout:
                logger.warning(f"Request to node {node} timed out. Retry {i + 1}/{retries}...")
            except requests.exceptions.RequestException as e:
                logger.error(f"Could not connect to node {node}: {e}. Retry {i + 1}/{retries}...")
            except json.JSONDecodeError:
                logger.error(f"Failed to decode JSON from node {node}")
                status[node] = 'error'
                break  # Don't retry if JSON is malformed; the node's response is likely broken.
            
            # Exponential backoff before the next retry.
            if i < retries - 1:
                time.sleep(backoff_factor * (2 ** i))
            else:
                # If all retries fail, mark the node as offline.
                logger.error(f"All retries failed for node {node}.")
                status[node] = 'offline'
    return status

from langchain_core.messages import HumanMessage, SystemMessage

llm = ChatOpenAI(
    api_key=os.getenv("GROK_API_KEY"),
    base_url="https://api.x.ai/v1",
    model=os.getenv("MODEL_NAME"),
    temperature=0.5
)

def get_llm_recommendations(status: Dict[str, Any]) -> str:
    """
    Sends node status to the LLM to get a traffic distribution recommendation,
    with retry logic for the API call.

    Args:
        client: The OpenAI API client.
        status: The current status of the nodes.
        model_name: The name of the OpenAI model to use.

    Returns:
        A recommendation string from the LLM, or a fallback message if an error occurs.
    """
    # The prompt is engineered to guide the LLM towards a specific, actionable response.
    prompt = f"""The current node statuses are: {status}.
    As a helpful load balancer assistant with a PhD in computer science, please provide a recommendation for traffic distribution in a single sentence.
    The recommendation must contain the IP address and port of the single best node to send traffic to.
    Example response: 'Send traffic to 127.0.0.1:8081'"""

    retries = 3
    backoff_factor = 1
    for i in range(retries):
        try:
            response = llm.invoke([
                SystemMessage(content="You are a helpful load balancer assistant with a PhD in computer science."),
                HumanMessage(content=prompt)
            ])
            recommendation = response.content
            # Return the recommendation if it's not empty.
            if recommendation:
                return recommendation
            else:
                logger.warning("LLM returned an empty recommendation.")
        except Exception as e:
            logger.error(f"Error getting LLM recommendation: {e}. Retry {i + 1}/{retries}...")
            # Exponential backoff before the next retry.
            if i < retries - 1:
                time.sleep(backoff_factor * (2 ** i))
            else:
                logger.error("All retries failed for LLM recommendation.")
                return "No recommendation available."
    return "No recommendation available."

def parse_llm_recommendation(recommendation: str, nodes: List[str]) -> Optional[str]:
    """
    Parses the LLM's recommendation string to extract a valid target node.

    Args:
        recommendation: The raw recommendation string from the LLM.
        nodes: A list of available node URLs to validate against.

    Returns:
        The target node URL if found in the recommendation, otherwise None.
    """
    logger.info(f"Parsing LLM recommendation: '{recommendation}'")
    # This simple parsing logic checks if a known node's address is present in the string.
    for node in nodes:
        if node in recommendation:
            logger.info(f"Found target node {node} in recommendation.")
            return node
    logger.warning("No valid target node found in the recommendation.")
    return None

def adjust_traffic(recommendation: str, traffic: List[Dict[str, Any]], nodes: List[str]) -> None:
    """
    Adjusts traffic distribution based on the LLM's parsed recommendation.

    Args:
        recommendation: The recommendation string from the LLM.
        traffic: A list of simulated traffic requests to be distributed.
        nodes: A list of all available nodes.
    """
    # Parse the recommendation to get a specific target node.
    target_node = parse_llm_recommendation(recommendation, nodes)

    # If parsing fails or the recommended node is not valid, fall back to random distribution.
    if not target_node:
        logger.warning("No valid node in recommendation, distributing traffic randomly.")
        for request in traffic:
            selected_node = random.choice(nodes)
            # In a real scenario, you would dispatch the request here.
            logger.debug(f"Sending request {request.get('id')} to randomly selected node {selected_node}")
        return

    # If a target node is successfully parsed, send all traffic to it.
    logger.info(f"Distributing all traffic to recommended node: {target_node}")
    for request in traffic:
        # This is where you would implement the actual request sending logic.
        logger.debug(f"Sending request {request.get('id')} to {target_node}")
        # Example of what the request sending logic might look like:
        # try:
        #     requests.post(f"http://{target_node}/", json=request, timeout=5)
        # except requests.exceptions.RequestException as e:
        #     logger.error(f"Failed to send request to {target_node}: {e}")