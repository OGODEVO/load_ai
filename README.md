# AI-Powered Load Balancer

This project implements an AI-powered load balancer that uses a large language model (LLM) to make intelligent traffic distribution decisions. The load balancer monitors the health and load of multiple server nodes and uses the LLM's recommendations to route traffic to the most suitable node.

## Description

The AI-powered load balancer is designed to optimize resource utilization and ensure high availability of services. It works by continuously performing the following steps:

1.  **Node Health and Load Monitoring:** The load balancer periodically checks the status of each server node by making an HTTP request to a `/load` endpoint. It retrieves the current load of each node and identifies any offline or unresponsive nodes.

2.  **LLM-Powered Recommendations:** The load balancer sends the node status information to a large language model (LLM) and requests a recommendation for traffic distribution. The LLM analyzes the node statuses and provides a recommendation in natural language, such as "Send traffic to 127.0.0.1:8081".

3.  **Traffic Adjustment:** The load balancer parses the LLM's recommendation to identify the target node. It then adjusts the traffic distribution accordingly, routing all incoming requests to the recommended node. If the LLM's recommendation is invalid or unavailable, the load balancer falls back to a random traffic distribution strategy.

The project uses the `langchain` library to interact with the LLM and `Flask` to create a simple server that simulates a node.

## Installation

To install the necessary dependencies, run the following command:

```bash
pip install -r requirements.txt
```

## Usage

1.  **Set up the environment variables:**

    Create a `.env` file in the root directory of the project and add the following variables:

    ```
    GROK_API_KEY="YOUR_API_KEY"
    MODEL_NAME="YOUR_MODEL_NAME"
    ```

2.  **Start the server nodes:**

    Open multiple terminal windows and run the following command in each window to start the server nodes on different ports:

    ```bash
    python server.py 8080
    python server.py 8081
    python server.py 8082
    ```

3.  **Run the load balancer:**

    In a separate terminal window, run the following command to start the load balancer:

    ```bash
    python main.py
    ```

The load balancer will start monitoring the server nodes and distributing traffic based on the LLM's recommendations.

## Project Structure

The project is structured as follows:

```
.
├── datalogs.py
├── main.py
├── pyproject.toml
├── README.md
├── server.py
├── tools.py
└── traffic.py
```

*   `main.py`: The main entry point of the application.
*   `tools.py`: Contains functions for checking node status, getting LLM recommendations, and adjusting traffic.
*   `traffic.py`: Generates simulated traffic data.
*   `server.py`: A Flask server that simulates a node.
*   `datalogs.py`: Sets up a logger for the application.
*   `pyproject.toml`: The project's dependency file.
*   `README.md`: This file.

## Contributing

Contributions to this project are welcome. To contribute, please follow these steps:

1.  Fork the repository.
2.  Create a new branch for your feature or bug fix.
3.  Make your changes and commit them with a descriptive commit message.
4.  Push your changes to your forked repository.
5.  Create a pull request to the main repository.

## License

This project is licensed under the MIT License. See the `LICENSE` file for more information.
