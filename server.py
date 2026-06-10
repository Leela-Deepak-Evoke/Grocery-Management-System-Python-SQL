from flask import Flask, request, jsonify
from flask_cors import CORS

import productsData
from call_sql_connection import get_sql_connection

app = Flask(__name__)

# Enable CORS for React Frontend
CORS(app)

# Create DB Connection
connection = get_sql_connection()


@app.route('/')
def home():
    return jsonify({
        "message": "Grocery Store Management API Running"
    })


# --------------------------------------------------
# GET ALL PRODUCTS
# --------------------------------------------------
@app.route('/getProducts', methods=['GET'])
def get_products():
    try:
        products = productsData.get_all_products(connection)

        return jsonify({
            "success": True,
            "data": products
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# --------------------------------------------------
# INSERT PRODUCT
# --------------------------------------------------
@app.route('/insertProduct', methods=['POST'])
def insert_product():
    try:
        request_payload = request.get_json()

        print("Received Product:", request_payload)

        required_fields = [
            'product_name',
            'uom_id',
            'price_per_unit'
        ]

        for field in required_fields:
            if field not in request_payload:
                return jsonify({
                    "success": False,
                    "message": f"{field} is required"
                }), 400

        result = productsData.insert_new_product(
            connection,
            request_payload
        )

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# --------------------------------------------------
# DELETE PRODUCT
# --------------------------------------------------
@app.route('/deleteProduct/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    try:
        print("Deleting Product:", product_id)

        result = productsData.delete_product(
            connection,
            product_id
        )

        return jsonify(result)

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500



# --------------------------------------------------
# APPLICATION START
# --------------------------------------------------
if __name__ == "__main__":
    print("======================================")
    print(" Grocery Store Management API")
    print(" Flask Server Started")
    print(" URL: http://127.0.0.1:5050")
    print("======================================")

    app.run(
        port=5050,
        debug=True
    )