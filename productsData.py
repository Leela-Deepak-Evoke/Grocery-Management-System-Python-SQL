from call_sql_connection import get_sql_connection


def get_all_products(connection):
    cursor = connection.cursor()

    query = """
    SELECT p.product_id,
           p.name,
           p.uom_id,
           p.price_per_unit,
           u.uom_name
    FROM product_table p
    INNER JOIN uom u
    ON p.uom_id = u.uom_id;
    """

    cursor.execute(query)

    response = []

    for product_id, name, uom_id, price_per_unit, uom_name in cursor:
        response.append(
            {
                "product_id": product_id,
                "name": name,
                "uom_id": uom_id,
                "price_per_unit": price_per_unit,
                "uom_name": uom_name,
            }
        )

    cursor.close()
    return response


def insert_new_product(connection, product):
    cursor = connection.cursor()

    # Check if product already exists
    check_query = """
    SELECT product_id
    FROM product_table
    WHERE name = %s;
    """

    cursor.execute(check_query, (product["product_name"],))
    existing_product = cursor.fetchone()

    if existing_product:
        cursor.close()
        return {
            "success": False,
            "message": f"Product '{product['product_name']}' already exists.",
        }

    # Insert product
    insert_query = """
    INSERT INTO product_table
    (name, uom_id, price_per_unit)
    VALUES (%s, %s, %s);
    """

    data = (product["product_name"], product["uom_id"], product["price_per_unit"])

    cursor.execute(insert_query, data)
    connection.commit()

    product_id = cursor.lastrowid
    cursor.close()

    return {
        "success": True,
        "message": "Product inserted successfully.",
        "product_id": product_id,
    }


def delete_product(connection, product_id):
    cursor = connection.cursor()

    # Check if product is used in orders
    query = """
    SELECT COUNT(*)
    FROM order_details
    WHERE product_id = %s
    """

    cursor.execute(query, (product_id,))
    count = cursor.fetchone()[0]

    if count > 0:
        cursor.close()
        return {
            "success": False,
            "message": "Cannot delete product because it is used in existing orders.",
        }

    delete_query = """
    DELETE FROM product_table
    WHERE product_id = %s
    """

    cursor.execute(delete_query, (product_id,))
    connection.commit()

    cursor.close()

    return {"success": True, "message": "Product deleted successfully."}


if __name__ == "__main__":
    connection = get_sql_connection()

    # Insert Product
    result = insert_new_product(
        connection, {"product_name": "carrots", "uom_id": 1, "price_per_unit": 10}
    )

    print(result)

    # Delete Product
    delete_result = delete_product(connection, 12)

    print(delete_result)

    # Display Products
    print("\nProducts List:")
    products = get_all_products(connection)

    for product in products:
        print(product)

    connection.close()
