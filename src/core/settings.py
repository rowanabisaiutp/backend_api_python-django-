DATABASES = {
    'default': {
        'ENGINE': 'mysql.connector.django',
        'NAME': 'admin_pos',
        'USER': 'root',
        'PASSWORD': 'root',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}