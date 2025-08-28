import pymysql

try:
    db = pymysql.connect(
            host="localhost",
            user="root",
            password="Amancebo0818",
            database="login"
        ) 
except Exception as error:
    print(f"a ocurrido este error en la conexion: {error}")

