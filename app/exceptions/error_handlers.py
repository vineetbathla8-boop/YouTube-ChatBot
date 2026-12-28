from flask import jsonify

from pydantic import ValidationError

from werkzeug.exceptions import HTTPException


def register_error_handlers(app):

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):

        return jsonify({

            "status": "error",

            "message": "Invalid request data",

            "details": error.errors(
                include_context=False,
                include_input=False,
                include_url=False
            )

        }), 400


    @app.errorhandler(ValueError)
    def handle_value_error(error):

        return jsonify({

            "status": "error",

            "message": "Invalid input or video state"

        }), 400


    @app.errorhandler(HTTPException)
    def handle_http_error(error):

        return jsonify({

            "status": "error",

            "message": error.description

        }), error.code


    @app.errorhandler(Exception)
    def handle_unexpected_error(error):

        app.logger.exception(
            "Unexpected application error"
        )

        return jsonify({

            "status": "error",

            "message": "Internal server error"

        }), 500