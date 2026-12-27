from http.client import OK, INTERNAL_SERVER_ERROR, BAD_REQUEST
from flask import Flask, jsonify, request
from persistence.giphy_manager import GiphyManager, PersistenceException

MAX_LIMIT = 50

giphy_manager = GiphyManager()

app = Flask(__name__)

@app.route('/', methods=['GET'])
def home():
    return 'Welcome in GIFunny backend'

@app.route('/gifs', methods=['GET'])
def retrieve_gifs_by_query():
    try:
        args = request.args
        if ('query' not in args) or ('limit' not in args):
            return jsonify(
                {
                    'message': 'Failure: bad arguments!',
                    'data': []
                }
            ), BAD_REQUEST
        query = args['query']
        try:
            limit = int(args['limit'])
        except ValueError:
            return jsonify({'message': 'Failure: limit must be an integer!', 'data': []}), BAD_REQUEST
        if not 1 <= limit <= MAX_LIMIT:
            return jsonify({'message': f'Failure: limit must be between 1 and {MAX_LIMIT}!', 'data': []}), BAD_REQUEST
        gifs = giphy_manager.get_gifs(query, limit=limit)
        gifs_dict = [gif.to_dict() for gif in gifs]
        return jsonify(
            {
                'message': 'Success',
                'data': gifs_dict
            }
        ), OK
    except PersistenceException as e:
        app.logger.error('GIPHY request failed: %s', e)
        return jsonify(
            {
                'message': 'Error retrieving the gifs.',
                'data': []
            }
        ), INTERNAL_SERVER_ERROR
    except Exception as e:
        app.logger.error('Unexpected error: %s', type(e).__name__)
        return jsonify({
            'message': 'Generic server error.',
            'data': []
        }), INTERNAL_SERVER_ERROR

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)