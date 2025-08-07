from flask import Flask, request, jsonify
from final_zip_game import generate_zip_stage
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
@app.route('/')
def home():
    return "🎮 Welcome to the Zip Stage Generator API!"

@app.route('/generate_stage', methods=['GET'])
def generate_stage():
    try:
        # Get parameters from query string
        rows = int(request.args.get('rows', 6))
        cols = int(request.args.get('cols', 6))
        difficulty = request.args.get('difficulty', 'E').upper()
        stage_id = int(request.args.get('stage_id', 1))
        level = int(request.args.get('level', 1))
        num_points = int(request.args.get('num_points', 8))
        seed = request.args.get('seed', None)
        seed = int(seed) if seed is not None else None

        # Generate stage
        stage_data = generate_zip_stage(
            rows=rows,
            cols=cols,
            difficulty=difficulty,
            stage_id=stage_id,
            level=level,
            num_points=num_points,
            seed=seed
        )

        return jsonify(stage_data)

    except Exception as e:
        return jsonify({
            "ResponseCode": 500,
            "ResponseMessage": f"Error: {str(e)}"
        })

if __name__ == '__main__':
    import os
    port = int(os.environ.get("PORT", 5000))  # Render provides PORT env var
    app.run(host='0.0.0.0', port=port)


