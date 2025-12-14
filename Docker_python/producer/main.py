from fastapi import FastAPI
import psycopg2, pika, json

app = FastAPI()

@app.post("/orders")
def create_order(order: dict):
    conn = psycopg2.connect(
        host="postgres",
        database="orders",
        user="user",
        password="password"
    )
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO orders (product, status) VALUES (%s, %s)",
        (order["product"], "CREATED")
    )
    conn.commit()
    cur.close()
    conn.close()

    connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
    channel = connection.channel()
    channel.queue_declare(queue="orders")
    channel.basic_publish(
        exchange="",
        routing_key="orders",
        body=json.dumps(order)
    )
    connection.close()

    return {"message": "Order created"}