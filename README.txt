VETERINARIA RÍOS - APLICACIÓN PROFESIONAL

Contenido:
- app.py: aplicación Streamlit
- requirements.txt: dependencias necesarias

INSTALACIÓN EN STREAMLIT COMMUNITY CLOUD:
1. Descomprime este ZIP.
2. Sube app.py y requirements.txt a la raíz de tu repositorio GitHub.
3. Configura Streamlit para ejecutar app.py.
4. El código de acceso inicial se conserva en el código de la aplicación.

RESPALDOS:
La aplicación permite descargar un respaldo JSON e importar un respaldo JSON desde el apartado Copias de seguridad.
Guarda las copias JSON fuera del alojamiento (por ejemplo, en tu computadora y una ubicación segura adicional).

IMPORTANTE:
Esta versión utiliza SQLite en el directorio de la aplicación. En alojamientos efímeros, la base SQLite puede reiniciarse o desaparecer al reiniciar/re-desplegar. El respaldo JSON permite restaurar una copia descargada, pero no conserva automáticamente los cambios posteriores a esa copia. Para almacenamiento persistente automático se debe conectar una base de datos externa.
