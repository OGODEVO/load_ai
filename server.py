from flask import Flask, jsonify
import random
import datalogs

# Initialize the logger to capture detailed operational messages.
logger = datalogs.setup_logger()

app = Flask(__name__)

@app.route('/load')
def get_load():
    """Returns a dummy load value and logs the request."""
    load = random.uniform(0, 100)
    logger.info(f"Load requested. Returning load: {load:.2f}")
    return jsonify({'load': load})

if __name__ == '__main__':
    import sys
    # Default to port 5000 if no argument is provided
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    logger.info(f"Starting server on port {port}")
    app.run(port=port)

