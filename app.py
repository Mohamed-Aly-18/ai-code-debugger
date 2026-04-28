import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv
from routes.debug_routes import debug_bp

load_dotenv()


def create_app():
    app = Flask(__name__)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    app.register_blueprint(debug_bp, url_prefix="/api")
    return app


if __name__ == "__main__":
    app = create_app()
    port = int(os.getenv("PORT", 5000))
    print(f"\n AI Debugger running at http://localhost:{port}")
    print("Open frontend/index.html in your browser\n")
    app.run(host="0.0.0.0", port=port, debug=False)
