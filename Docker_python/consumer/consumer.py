import pika, psycopg2, json

def callback(ch, method, properties, body):
    order = json.loads(body)
    conn = psycopg2.connect(
        host="postgres",
        database="orders",
        user="user",
        password="password"
    )
    cur = conn.cursor()
    cur.execute(
        "UPDATE orders SET status='PROCESSED' WHERE product=%s",
        (order["product"],)
    )
    conn.commit()
    cur.close()
    conn.close()

connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
channel = connection.channel()
channel.queue_declare(queue="orders")
channel.basic_consume(queue="orders", on_message_callback=callback, auto_ack=True)
channel.start_consuming()