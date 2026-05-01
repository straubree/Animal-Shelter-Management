import mariadb

def get_connection():
    return mariadb.connect(
        host="127.0.0.1",
        user="root",
        password="23-00205",
        database="AnimalShelterDB",
        port=3307
    )
