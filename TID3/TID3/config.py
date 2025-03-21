SECRET_KEY = 'capitaoamerica.'

SQLALCHEMY_DATABASE_URI = \
    '{dbms}://{username}:{password}@{server}:{port}/{database}'.format(
        dbms='mysql+mysqlconnector',
        username='JoaoPedroAFLuz',
        password='docker',
        server='localhost',
        port='3306',
        database='ParkAssistent'
)