# app_flask.py
from flask import Flask, jsonify, send_from_directory, render_template # <-- render_template is no longer needed for index, but we keep it for good practice
import os
import pipeline_logic 
import config 

app = Flask(__name__)

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_VIDEO_ABSPATH = os.path.join(PROJECT_ROOT, config.OUTPUT_VIDEO_FOLDER)

# v-- THIS ENTIRE FUNCTION IS CHANGED --v
@app.route('/')
def index():
    """Serves the main HTML page from the root directory."""
    # Instead of rendering a template, we send a static file from the main project folder.
    return send_from_directory(PROJECT_ROOT, 'index.html')
# ^-- THIS ENTIRE FUNCTION IS CHANGED --^

@app.route('/generate_video', methods=['POST'])
def trigger_video_generation():
    print("Flask: Received request to /generate_video")
    
    missing_configs = []
    if any(k.startswith("YOUR_") for k in [config.NEWS_API_KEY, config.PEXELS_API_KEY, config.GEMINI_API_KEY]):
        missing_configs.append("One or more API keys are placeholders in config.py.")
    if not os.path.isfile(config.TEXT_FONT):
        missing_configs.append(f"Font file '{config.TEXT_FONT}' not found.")
        
    if missing_configs:
        print(f"Flask: Configuration error(s): {'; '.join(missing_configs)}")
        return jsonify({"success": False, "error_message": f"Configuration Error(s): {'; '.join(missing_configs)}"}), 500

    results = pipeline_logic.run_video_generation_pipeline()
    
    if results.get("success") and results.get("video_path"):
        filename = os.path.basename(results["video_path"])
        results["video_url"] = f"/{config.OUTPUT_VIDEO_FOLDER}/{filename}"
    
    print(f"Flask: Sending results to client: {results}")
    return jsonify(results)

@app.route(f'/{config.OUTPUT_VIDEO_FOLDER}/<path:filename>') 
def serve_video_file(filename):
    print(f"Flask: Serving video '{filename}' from '{OUTPUT_VIDEO_ABSPATH}'")
    return send_from_directory(OUTPUT_VIDEO_ABSPATH, filename, as_attachment=False)

if __name__ == '__main__':
    pipeline_logic.create_necessary_folders() 
    print("Flask server starting...")
    print(f"Visit http://127.0.0.1:5000 in your browser.")
    app.run(debug=True, host='0.0.0.0', port=5000)